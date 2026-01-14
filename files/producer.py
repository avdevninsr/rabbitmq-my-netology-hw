import pika

RABBITMQ_HOST = '192.168.0.108'

credentials = pika.PlainCredentials('tankist', 'tankist2')
parameters = pika.ConnectionParameters(
    host=RABBITMQ_HOST,
    credentials=credentials
)

connection = pika.BlockingConnection(parameters)
channel = connection.channel()

channel.queue_declare(queue='hello')

message = 'Hello RabbitMQ!'
channel.basic_publish(
    exchange='',
    routing_key='hello',
    body=message
)

print(f" [x] Sent '{message}'")

connection.close()