import json
from asgiref.sync import async_to_sync
from channels.generic.websocket import WebsocketConsumer
from channels.db import database_sync_to_async
from .models import Conversation, Message


class ChatConsumer(WebsocketConsumer):
    def connect(self):
        self.user = self.scope["user"]
        if not self.user.is_authenticated:
            self.close()
            return

        self.conversation_id = self.scope["url_route"]["kwargs"]["conversation_id"]

        # Security check: only participants can join
        if not self.can_join_conversation():
            self.close()
            return

        self.room_group_name = f"chat_{self.conversation_id}"

        async_to_sync(self.channel_layer.group_add)(
            self.room_group_name, self.channel_name
        )
        self.accept()

    def disconnect(self, close_code):
        async_to_sync(self.channel_layer.group_discard)(
            self.room_group_name, self.channel_name
        )

    def receive(self, text_data):
        data = json.loads(text_data)
        message_content = data.get("message", "").strip()
        if not message_content:
            return

        # Save to database
        self.save_message(message_content)

        # Broadcast to the group (both users)
        async_to_sync(self.channel_layer.group_send)(
            self.room_group_name,
            {
                "type": "chat_message",
                "message": message_content,
                "sender": self.user.username,
                "sender_id": self.user.id,
            }
        )

    def chat_message(self, event):
        self.send(text_data=json.dumps({
            "message": event["message"],
            "sender": event["sender"],
            "sender_id": event["sender_id"],
        }))

    def can_join_conversation(self):
        try:
            conv = Conversation.objects.get(id=self.conversation_id)
            return self.user in conv.participants.all()
        except Conversation.DoesNotExist:
            return False

    @database_sync_to_async
    def save_message(self, content):
        conv = Conversation.objects.get(id=self.conversation_id)
        Message.objects.create(
            conversation=conv,
            sender=self.user,
            content=content
        )