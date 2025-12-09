# import json
from channels.generic.websocket import AsyncWebsocketConsumer


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.group_name = "chat"
        await self.channel_layer.group_add(  # type: ignore
            self.group_name, self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(  # type: ignore
            self.group_name, self.channel_name
        )

    async def receive(self, text_data: str):
        # text_data_json = json.loads(text_data)
        # message = text_data_json["message"]
        # self.send(text_data=json.dumps({"message": message}))
        if text_data == "ping":
            return
        await self.channel_layer.group_send(  # type: ignore
            self.group_name, {"type": "send_data", "message": text_data}
        )

    async def send_data(self, data):
        await self.send(text_data=data["message"])
