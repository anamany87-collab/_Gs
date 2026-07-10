from django.views.generic import ListView, CreateView, DetailView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone

from .models import Gs_Group, Gs_GroupMember, Gs_GroupInvite, Gs_GroupMessage
from .forms import GroupCreateForm, GroupMessageForm


class GroupListView(LoginRequiredMixin, ListView):
    model = Gs_Group
    template_name = 'messages/group_list.html'
    context_object_name = 'groups'
    paginate_by = 12

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        user_group_ids = Gs_GroupMember.objects.filter(user=user).values_list('group_id', flat=True)
        return queryset.filter(
            Q(visibility=Gs_Group.Visibility.PUBLIC) |
            Q(id__in=user_group_ids)
        ).distinct().select_related('creator')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['my_groups'] = (
            Gs_GroupMember.objects.filter(user=self.request.user)
            .select_related('group')
            .order_by('-joined_at')[:6]
        )
        return context


class GroupCreateView(LoginRequiredMixin, CreateView):
    model = Gs_Group
    form_class = GroupCreateForm
    template_name = 'messages/group_form.html'
    success_url = reverse_lazy('gs_messages:list')

    def form_valid(self, form):
        form.instance.creator = self.request.user
        # Model's save() automatically makes creator SUPER_ADMIN
        return super().form_valid(form)


class GroupDetailView(LoginRequiredMixin, DetailView):
    model = Gs_Group
    template_name = 'messages/group_detail.html'
    context_object_name = 'group'

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        user_group_ids = Gs_GroupMember.objects.filter(user=user).values_list('group_id', flat=True)
        return qs.filter(
            Q(visibility=Gs_Group.Visibility.PUBLIC) |
            Q(id__in=user_group_ids)
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        group = self.object
        user = self.request.user

        membership = Gs_GroupMember.objects.filter(group=group, user=user).first()
        context['is_member'] = bool(membership)
        context['membership'] = membership

        if membership:
            context['messages'] = (
                group.messages.select_related('sender')
                .order_by('created_at')[:100]
            )
            context['members'] = (
                group.members.select_related('user')
                .order_by('-role', 'joined_at')
            )
            context['message_form'] = GroupMessageForm()
            context['can_manage'] = membership.role in [
                Gs_GroupMember.Role.SUPER_ADMIN,
                Gs_GroupMember.Role.SUB_ADMIN
            ]
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if not Gs_GroupMember.objects.filter(group=self.object, user=request.user).exists():
            messages.error(request, "You must be a member to send messages.")
            return redirect('gs_messages:detail', pk=self.object.pk)

        form = GroupMessageForm(request.POST)
        if form.is_valid():
            msg = form.save(commit=False)
            msg.group = self.object
            msg.sender = request.user
            msg.save()
            messages.success(request, "Message sent!")
        return redirect('gs_messages:detail', pk=self.object.pk)


class JoinGroupView(LoginRequiredMixin, View):
    def post(self, request, pk):
        group = get_object_or_404(Gs_Group, pk=pk)
        if Gs_GroupMember.objects.filter(group=group, user=request.user).exists():
            messages.info(request, "You're already a member.")
            return redirect('gs_messages:detail', pk=pk)

        if group.visibility == Gs_Group.Visibility.PUBLIC:
            Gs_GroupMember.objects.create(
                group=group, user=request.user, role=Gs_GroupMember.Role.MEMBER
            )
            messages.success(request, f"You joined {group.name}!")
        else:
            messages.error(request, "This is not a public group. You need an invite link.")
        return redirect('gs_messages:detail', pk=pk)


class LeaveGroupView(LoginRequiredMixin, View):
    def post(self, request, pk):
        group = get_object_or_404(Gs_Group, pk=pk)
        membership = Gs_GroupMember.objects.filter(group=group, user=request.user).first()
        if membership:
            if membership.role == Gs_GroupMember.Role.SUPER_ADMIN:
                other_super = Gs_GroupMember.objects.filter(
                    group=group, role=Gs_GroupMember.Role.SUPER_ADMIN
                ).exclude(user=request.user).exists()
                if not other_super:
                    messages.error(request, "You are the last Super Admin. Transfer ownership first.")
                    return redirect('gs_messages:detail', pk=pk)
            membership.delete()
            messages.success(request, f"You left {group.name}.")
        return redirect('gs_messages:list')


class JoinViaInviteView(LoginRequiredMixin, View):
    def get(self, request, code):
        invite = get_object_or_404(
            Gs_GroupInvite, code=code, used_by__isnull=True
        )
        group = invite.group

        if Gs_GroupMember.objects.filter(group=group, user=request.user).exists():
            messages.info(request, "You're already a member.")
            return redirect('gs_messages:detail', pk=group.pk)

        Gs_GroupMember.objects.create(
            group=group, user=request.user, role=Gs_GroupMember.Role.MEMBER
        )
        invite.used_by = request.user
        invite.used_at = timezone.now()
        invite.save()

        messages.success(request, f"You joined {group.name} via invite!")
        return redirect('gs_messages:detail', pk=group.pk)


class CreateGroupInviteView(LoginRequiredMixin, View):
    def post(self, request, pk):
        group = get_object_or_404(Gs_Group, pk=pk)
        try:
            membership = Gs_GroupMember.objects.get(group=group, user=request.user)
            if membership.role not in [Gs_GroupMember.Role.SUPER_ADMIN, Gs_GroupMember.Role.SUB_ADMIN]:
                messages.error(request, "Only admins can create invites.")
                return redirect('gs_messages:detail', pk=pk)
        except Gs_GroupMember.DoesNotExist:
            return redirect('gs_messages:detail', pk=pk)

        invite = Gs_GroupInvite.objects.create(group=group, created_by=request.user)
        invite_url = request.build_absolute_uri(
            reverse('gs_messages:join_invite', kwargs={'code': invite.code})
        )
        messages.success(request, f"Invite created! Link: {invite_url}")
        return redirect('gs_messages:detail', pk=pk)


class ManageGroupMemberView(LoginRequiredMixin, View):
    def post(self, request, pk, member_pk):
        group = get_object_or_404(Gs_Group, pk=pk)
        try:
            current = Gs_GroupMember.objects.get(group=group, user=request.user)
            if current.role not in [Gs_GroupMember.Role.SUPER_ADMIN, Gs_GroupMember.Role.SUB_ADMIN]:
                messages.error(request, "Permission denied.")
                return redirect('gs_messages:detail', pk=pk)
        except Gs_GroupMember.DoesNotExist:
            return redirect('gs_messages:detail', pk=pk)

        target = get_object_or_404(Gs_GroupMember, pk=member_pk, group=group)
        action = request.POST.get('action')

        if action == 'remove':
            if target.user == request.user:
                messages.error(request, "Use the Leave button to remove yourself.")
            elif target.role == Gs_GroupMember.Role.SUPER_ADMIN and current.role != Gs_GroupMember.Role.SUPER_ADMIN:
                messages.error(request, "Only Super Admins can remove other Super Admins.")
            else:
                target.delete()
                messages.success(request, "Member removed.")
        elif action == 'promote' and current.role == Gs_GroupMember.Role.SUPER_ADMIN:
            if target.role == Gs_GroupMember.Role.MEMBER:
                target.role = Gs_GroupMember.Role.SUB_ADMIN
            elif target.role == Gs_GroupMember.Role.SUB_ADMIN:
                target.role = Gs_GroupMember.Role.SUPER_ADMIN
            target.save()
            messages.success(request, f"Promoted {target.user} to {target.get_role_display()}.")

        return redirect('gs_messages:detail', pk=pk)