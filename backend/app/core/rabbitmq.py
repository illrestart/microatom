import aio_pika
from app.core.config import settings

connection = None
channel = None


async def get_rabbitmq_connection():
    global connection
    if connection is None or connection.is_closed:
        connection = await aio_pika.connect_robust(settings.RABBITMQ_URL)
    return connection


async def get_rabbitmq_channel():
    global channel
    conn = await get_rabbitmq_connection()
    if channel is None or channel.is_closed:
        channel = await conn.channel()
    return channel


async def publish_message(queue_name: str, message: str):
    channel = await get_rabbitmq_channel()
    await channel.default_exchange.publish(
        aio_pika.Message(body=message.encode()),
        routing_key=queue_name,
    )


async def close_rabbitmq():
    global connection, channel
    if channel and not channel.is_closed:
        await channel.close()
    if connection and not connection.is_closed:
        await connection.close()
