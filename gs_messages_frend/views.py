from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from .models import Conversation, Message
from .forms import UserSearchForm, MessageForm
from django.contrib.auth.models import User
from django.db.models import Q
from django.http import JsonResponse

User = get_user_model()


@login_required
def user_list(request):
    users = User.objects.exclude(id=request.user.id)
    return render(request, 'chat/user_list.html', {
        'users': users
    })


@login_required
def start_chat(request, user_id):
    other_user = get_object_or_404(User, id=user_id)

    if other_user == request.user:
        return redirect("gs_messages_frend:chat_room")

    conversation = Conversation.objects.filter(
        participants=request.user
    ).filter(
        participants=other_user
    ).first()

    if not conversation:
        conversation = Conversation.objects.create()
        conversation.participants.add(request.user, other_user)

    return redirect(
        "gs_messages_frend:chat_room",
        user_id=other_user.id
    )

@login_required
def chat_room(request, user_id=None):
    users = User.objects.exclude(id=request.user.id)

    # Existing conversations
    message_users_qs = User.objects.filter(
        conversations__participants=request.user
    ).exclude(
        id=request.user.id
    ).distinct()

    message_users = []

    for u in message_users_qs:
        conversation = Conversation.objects.filter(
            participants=request.user
        ).filter(
            participants=u
        ).first()

        if not conversation:
            continue

        last_msg = conversation.messages.order_by(
            "-timestamp"
        ).first()

        if not last_msg:
            continue

        words = last_msg.content.split()
        preview = " ".join(words[:8])

        if len(words) > 8:
            preview += " ..."

        if last_msg.sender == request.user:
            preview = f"You: {preview}"

        u.last_message_preview = preview
        u.last_message_time = last_msg.timestamp

        u.unread_count = conversation.messages.filter(
            recipient=request.user,
            is_read=False
        ).exclude(
            sender=request.user
        ).count()

        message_users.append(u)

    message_users.sort(
        key=lambda x: x.last_message_time,
        reverse=True
    )


    recipient = None
    messages = []
    form = MessageForm()


    if user_id:
        recipient = get_object_or_404(
            User,
            id=user_id
        )

        conversation = Conversation.objects.filter(
            participants=request.user
        ).filter(
            participants=recipient
        ).first()


        if not conversation:
            conversation = Conversation.objects.create()

            conversation.participants.add(
                request.user,
                recipient
            )


        # Mark unread messages
        Message.objects.filter(
            conversation=conversation,
            recipient=request.user,
            is_read=False
        ).exclude(
            sender=request.user
        ).update(
            is_read=True
        )


        messages = conversation.messages.select_related(
            "sender"
        ).order_by(
            "timestamp"
        )


        if request.method == "POST":

            form = MessageForm(request.POST)

            if form.is_valid():

                new_message = Message.objects.create(
                    conversation=conversation,
                    sender=request.user,
                    recipient=recipient,
                    content=form.cleaned_data["content"]
                )


                if request.headers.get(
                    "x-requested-with"
                ) == "XMLHttpRequest":

                    return JsonResponse({
                        "success": True,
                        "message": {
                            "id": new_message.id,
                            "content": new_message.content,
                            "sender": new_message.sender.username,
                            "time": new_message.timestamp.strftime("%H:%M")
                        }
                    })


                return redirect(
                    "gs_messages_frend:chat_list",
                    user_id=recipient.id
                )


    return render(
        request,
        "chat/chat_room.html",
        {
            "users": users,
            "message_users": message_users,
            "recipient": recipient,
            "messages": messages,
            "form": form,
        }
)
    
@login_required
def user_search(request):
    form = UserSearchForm(request.GET or None)
    users = User.objects.none()
    query = ''

    if form.is_valid():
        query = form.cleaned_data.get('query', '').strip()
        if query:
            users = User.objects.filter(
                username__icontains=query
            ).exclude(id=request.user.id)

    if not query:
        users = User.objects.exclude(id=request.user.id)[:20]

    return render(request, 'chat/user_search.html', {
        'form': form,
        'users': users,
        'query': query,
    })



@login_required
def chat_list(request):
    message_users = []

    conversations = Conversation.objects.filter(
        participants=request.user
    ).prefetch_related(
        "participants",
        "messages"
    )

    for conversation in conversations:

        other_user = conversation.participants.exclude(
            id=request.user.id
        ).first()

        if not other_user:
            continue

        last_msg = conversation.messages.order_by(
            "-timestamp"
        ).first()

        if not last_msg:
            continue

        words = last_msg.content.split()
        preview = " ".join(words[:8])

        if len(words) > 8:
            preview += "..."

        if last_msg.sender == request.user:
            preview = f"You: {preview}"

        other_user.last_message_preview = preview
        other_user.last_message_time = last_msg.timestamp

        other_user.unread_count = conversation.messages.filter(
            recipient=request.user,
            is_read=False
        ).exclude(
            sender=request.user
        ).count()

        message_users.append(other_user)

    message_users.sort(
        key=lambda x: x.last_message_time,
        reverse=True
    )

    return render(
        request,
        "chat/chat_list.html",
        {
            "message_users": message_users,
        }
    )


@login_required
def messages_home(request):
    conversations = Conversation.objects.filter(
        participants=request.user
    ).prefetch_related(
        'participants',
        'messages'
    ).order_by('-updated_at')

    # Prepare the other user for each conversation
    for conv in conversations:
        conv.other_user = conv.participants.exclude(
            id=request.user.id
        ).first()

    # Users the current user has conversations with
    message_users = User.objects.filter(
        conversations__participants=request.user
    ).exclude(
        id=request.user.id
    ).distinct()

    return render(request, 'chat/message_home.html', {
        'conversations': conversations,
        'message_users': message_users,
    })