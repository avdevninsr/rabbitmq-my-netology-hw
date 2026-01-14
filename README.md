# Домашнее задание к занятию «Очереди RabbitMQ»
В процессе выполнения данного задания я сменил несколько виртуальных машин, поэтому имена хостов у одного и того же ip могут отличаться.
## Задание 1
Необходимо установить зависимости командой apt-get install -y curl gnupg apt-transport-https, но у меня они были установлены ранее.
Далее устанавливаем, запускаем rabbitmq-server и другие необходимые службы,  а также создаём пользователя tankist с паролем tankist2:
```
root@ubuntuserver:/home/tankist# apt-get install -y rabbitmq-server
root@ubuntuserver:/home/tankist# systemctl start rabbitmq-server
root@ubuntuserver:/home/tankist# systemctl enable rabbitmq-server
root@ubuntuserver:/home/tankist# rabbitmq-plugins enable rabbitmq_management
root@ubuntuserver:/home/tankist# systemctl restart rabbitmq-server
tankist@rus6497:~$ sudo rabbitmqctl add_user tankist tankist2
tankist@rus6497:~$ sudo rabbitmqctl set_user_tags tankist administrator
root@rus6497:/home/tankist# rabbitmqctl set_permissions -p / tankist ".*" ".*" ".*"
```
Проверка того, что пользователь tankist получил права администратора:
```
root@rus6497:/home/tankist# rabbitmqctl list_user_permissions tankist
Listing permissions for user "tankist" ...
vhost   configure       write   read
/       .*      .*      .*
```
Перезапускаем rabbitmq-server и заходим в веб интерфейс по адресу http://192.168.0.108:15672/#/
```
tankist@rus6497:~$ sudo systemctl restart rabbitmq-server
```
На рисунке ниже изображён веб интерфейс после выполнения приведённых выше команд.

<img src="files/z1.png" alt="Рисунок 1" width="auto" height="auto"></br>
Рисунок 1.1. Веб интерфейс после первичной настройки.

## Задание 2

Питон 3 устанавливается сразу вместе с ОС Linux Ubuntu Server 22.04-5. Далее необходимо установить установщик пакетов pip

```
root@rus6497:/home/tankist# apt-get install -y python3-pip
```
Далее устанавливаем библиотеку pika и создаём скрипты
```
tankist@rus6497:~$ pip3 install pika
tankist@rus6497:~$ mkdir -p ~/rabbitmq_test
tankist@rus6497:~$ cd ~/rabbitmq_test
tankist@rus6497:~/rabbitmq_test$ nano producer.py
tankist@rus6497:~/rabbitmq_test$ nano consumer.py
tankist@rus6497:~/rabbitmq_test$ sudo chmod 777 producer.py
tankist@rus6497:~/rabbitmq_test$ sudo chmod 777 consumer.py
```
Скрипт [producer.py](/files/producer.py)</br>
Скрипт [consumer.py](/files/consumer.py)</br>
Запуск скриптов:
```
tankist@rus6497:~/rabbitmq_test$ sudo chmod 777 producer.py
tankist@rus6497:~/rabbitmq_test$ sudo chmod 777 consumer.py
tankist@rus6497:~/rabbitmq_test$ python3 producer.py
 [x] Sent 'Hello RabbitMQ!'
tankist@rus6497:~/rabbitmq_test$ python3 consumer.py
 [*] Waiting for messages. To exit press CTRL+C
 [x] Received Hello RabbitMQ!
```
Результат отправки и приёма сообщения в веб интерфейсе представлен на рисунке ниже

<img src="files/z2.1.png" alt="Рисунок 2.1" width="auto" height="auto"></br>
Рисунок 2.1. Раздел Overview

<img src="files/z2.2.png" alt="Рисунок 2.2" width="auto" height="auto"></br>
Рисунок 2.2. Раздел Queues

## Задание 3

Настройка /etc/hosts на ОБЕИХ нодах:
```
root@rus6497:/home/tankist# nano /etc/hosts
root@rusubuntu:/home/tankist# nano /etc/hosts
```
В конец файла на каждой ВМ добавляем две строки:
```
192.168.0.108 rus6497
192.168.0.110 rusubuntu
```
Далее на ВМ 2 rusubuntu делаем всё то же самое, что и в Задании 1.</br>
Перед объединением нодов в кластер необходимо синхронизировать их куки:
```
root@rus6497:/home/tankist# cat /var/lib/rabbitmq/.erlang.cookie
Cu4wrzpkqiHkcvLBnSu5bwFpoP3vPnJFEInNAAG8sraVaNxaAGTj+lgs
root@rusubuntu:/home/tankist# systemctl stop rabbitmq-server
root@rusubuntu:/home/tankist# chmod 777 /var/lib/rabbitmq/.erlang.cookie
root@rusubuntu:/home/tankist# nano /var/lib/rabbitmq/.erlang.cookie

Cu4wrzpkqiHkcvLBnSu5bwFpoP3vPnJFEInNAAG8sraVaNxaAGTj+lgs

root@rusubuntu:/home/tankist# chmod 400 /var/lib/rabbitmq/.erlang.cookie
root@rusubuntu:/home/tankist# chown rabbitmq:rabbitmq /var/lib/rabbitmq/.erlang.cookie
root@rusubuntu:/home/tankist# chmod 400 /var/lib/rabbitmq/.erlang.cookie
root@rusubuntu:/home/tankist# systemctl start rabbitmq-server
root@rusubuntu:/home/tankist# chmod 777 /var/lib/rabbitmq/mnesia/rabbit@rusubuntu-feature_flags
root@rusubuntu:/home/tankist# rabbitmqctl stop_app
root@rusubuntu:/home/tankist# rabbitmqctl reset
root@rusubuntu:/home/tankist# rabbitmqctl join_cluster rabbit@rus6497
Clustering node rabbit@rusubuntu with rabbit@rus6497
The node is already a member of this cluster
root@rusubuntu:/home/tankist# rabbitmqctl start_app
Starting node rabbit@rusubuntu ...
```
На рисунке ниже продемонстрирован результат объединения двух нодов в кластер.

<img src="files/z3.1.png" alt="Рисунок 3.1" width="auto" height="auto"></br>
Рисунок 3.1. Демонстрация объединения нодов в кластер.</br>
Статус кластера на ВМ1:
```
root@rus6497:/home/tankist# rabbitmqctl cluster_status
Cluster status of node rabbit@rus6497 ...
Basics

Cluster name: rabbit@rus6497

Disk Nodes

rabbit@rus6497
rabbit@rusubuntu

Running Nodes

rabbit@rus6497
rabbit@rusubuntu

Versions

rabbit@rus6497: RabbitMQ 3.9.27 on Erlang 24.2.1
rabbit@rusubuntu: RabbitMQ 3.9.27 on Erlang 24.2.1

Maintenance status

Node: rabbit@rus6497, status: not under maintenance
Node: rabbit@rusubuntu, status: not under maintenance

Alarms

(none)

Network Partitions

(none)

Listeners

Node: rabbit@rus6497, interface: [::], port: 15672, protocol: http, purpose: HTTP API
Node: rabbit@rus6497, interface: [::], port: 25672, protocol: clustering, purpose: inter-node and CLI tool communication
Node: rabbit@rus6497, interface: [::], port: 5672, protocol: amqp, purpose: AMQP 0-9-1 and AMQP 1.0
Node: rabbit@rusubuntu, interface: [::], port: 15672, protocol: http, purpose: HTTP API
Node: rabbit@rusubuntu, interface: [::], port: 25672, protocol: clustering, purpose: inter-node and CLI tool communication
Node: rabbit@rusubuntu, interface: [::], port: 5672, protocol: amqp, purpose: AMQP 0-9-1 and AMQP 1.0

Feature flags

Flag: drop_unroutable_metric, state: enabled
Flag: empty_basic_get_metric, state: enabled
Flag: implicit_default_bindings, state: enabled
Flag: maintenance_mode_status, state: enabled
Flag: quorum_queue, state: enabled
Flag: stream_queue, state: enabled
Flag: user_limits, state: enabled
Flag: virtual_host_metadata, state: enabled
```
Статус кластера на ВМ2:
```
root@rusubuntu:/home/tankist# rabbitmqctl cluster_status
Cluster status of node rabbit@rusubuntu ...
Basics

Cluster name: rabbit@rusubuntu

Disk Nodes

rabbit@rus6497
rabbit@rusubuntu

Running Nodes

rabbit@rus6497
rabbit@rusubuntu

Versions

rabbit@rus6497: RabbitMQ 3.9.27 on Erlang 24.2.1
rabbit@rusubuntu: RabbitMQ 3.9.27 on Erlang 24.2.1

Maintenance status

Node: rabbit@rus6497, status: not under maintenance
Node: rabbit@rusubuntu, status: not under maintenance

Alarms

(none)

Network Partitions

(none)

Listeners

Node: rabbit@rus6497, interface: [::], port: 15672, protocol: http, purpose: HTTP API
Node: rabbit@rus6497, interface: [::], port: 25672, protocol: clustering, purpose: inter-node and CLI tool communication
Node: rabbit@rus6497, interface: [::], port: 5672, protocol: amqp, purpose: AMQP 0-9-1 and AMQP 1.0
Node: rabbit@rusubuntu, interface: [::], port: 15672, protocol: http, purpose: HTTP API
Node: rabbit@rusubuntu, interface: [::], port: 25672, protocol: clustering, purpose: inter-node and CLI tool communication
Node: rabbit@rusubuntu, interface: [::], port: 5672, protocol: amqp, purpose: AMQP 0-9-1 and AMQP 1.0

Feature flags

Flag: drop_unroutable_metric, state: enabled
Flag: empty_basic_get_metric, state: enabled
Flag: implicit_default_bindings, state: enabled
Flag: maintenance_mode_status, state: enabled
Flag: quorum_queue, state: enabled
Flag: stream_queue, state: enabled
Flag: user_limits, state: enabled
Flag: virtual_host_metadata, state: enabled
```
Далее в веб интерфейсе ВМ1 прописываем политику:

<img src="files/z3politika.png" alt="Рисунок 3.2" width="auto" height="auto"></br>
Рисунок 3.2. Создание политики.

<img src="files/z3politika2.png" alt="Рисунок 3.3" width="auto" height="auto"></br>
Рисунок 3.3. Политика создана.

Запускаем на ВМ1 скрипты из Задания 2:
```
tankist@rus6497:~/rabbitmq_test$ python3 producer.py
 [x] Sent 'Hello RabbitMQ!'
tankist@rus6497:~/rabbitmq_test$ sudo rabbitmqadmin get queue='hello'
+-------------+----------+---------------+-----------------+---------------+------------------+------------+-------------+
| routing_key | exchange | message_count |     payload     | payload_bytes | payload_encoding | properties | redelivered |
+-------------+----------+---------------+-----------------+---------------+------------------+------------+-------------+
| hello       |          | 0             | Hello RabbitMQ! | 15            | string           |            | False       |
+-------------+----------+---------------+-----------------+---------------+------------------+------------+-------------+
root@rusubuntu:/home/tankist# systemctl restart rabbitmq-server
root@rusubuntu:/home/tankist# rabbitmqadmin get queue='hello'
+-------------+----------+---------------+-----------------+---------------+------------------+------------+-------------+
| routing_key | exchange | message_count |     payload     | payload_bytes | payload_encoding | properties | redelivered |
+-------------+----------+---------------+-----------------+---------------+------------------+------------+-------------+
| hello       |          | 0             | Hello RabbitMQ! | 15            | string           |            | True        |
+-------------+----------+---------------+-----------------+---------------+------------------+------------+-------------+
```
Смотрим результат в веб интерфейсе ВМ1 и ВМ2:

<img src="files/z3.3.png" alt="Рисунок 3.4" width="auto" height="auto"></br>
Рисунок 3.4. Веб интерфейс ВМ1.

<img src="files/z3.2.png" alt="Рисунок 3.5" width="auto" height="auto"></br>
Рисунок 3.5. Веб интерфейс ВМ2.

Теперь отключем ноду на ВМ2:

```
root@rusubuntu:/home/tankist# systemctl stop rabbitmq-server
tankist@rus6497:~/rabbitmq_test$ python3 producer.py
 [x] Sent 'Hello RabbitMQ!'
tankist@rus6497:~/rabbitmq_test$ sudo rabbitmqadmin get queue='hello'
+-------------+----------+---------------+-----------------+---------------+------------------+------------+-------------+
| routing_key | exchange | message_count |     payload     | payload_bytes | payload_encoding | properties | redelivered |
+-------------+----------+---------------+-----------------+---------------+------------------+------------+-------------+
| hello       |          | 1             | Hello RabbitMQ! | 15            | string           |            | True        |
+-------------+----------+---------------+-----------------+---------------+------------------+------------+-------------+
```
Проверяем в веб интерфейсе:

<img src="files/z3.4.png" alt="Рисунок 3.6" width="auto" height="auto"></br>
Рисунок 3.6. Нода на ВМ2 отключена.

После включаем ноду на ВМ 2 и запускаем скрипт consumer.py на ВМ1 чтобы "закрыть" сообщение.

<img src="files/z3.5.png" alt="Рисунок 3.7" width="auto" height="auto"></br>
Рисунок 3.7. Повторное включение ноды на ВМ2 и "закрытие" сообщений.

Из - за некоторых технических проблем сообщения пришлось посылать дважды (это отразилось на графиках).