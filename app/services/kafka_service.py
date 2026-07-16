"""Kafka producer and consumer for voice events."""
from __future__ import annotations

import asyncio
import json
import logging
from typing import Any

from aiokafka import AIOKafkaConsumer, AIOKafkaProducer

from app.config.kafka import CONSUMED_TOPICS
from app.config.settings import settings

logger = logging.getLogger(__name__)


class KafkaService:
    def __init__(self) -> None:
        self.bootstrap_servers = settings.KAFKA_BOOTSTRAP_SERVERS
        self.producer: AIOKafkaProducer | None = None
        self.consumer: AIOKafkaConsumer | None = None
        self._consumer_task: asyncio.Task[None] | None = None

    async def start(self) -> None:
        """Start the Kafka producer and consumer."""
        try:
            self.producer = AIOKafkaProducer(
                bootstrap_servers=self.bootstrap_servers,
                client_id=settings.KAFKA_CLIENT_ID,
                value_serializer=lambda v: json.dumps(v).encode("utf-8"),
            )
            await self.producer.start()
            logger.info("Kafka producer started")
            
            self.consumer = AIOKafkaConsumer(
                *CONSUMED_TOPICS,
                bootstrap_servers=self.bootstrap_servers,
                group_id=settings.KAFKA_CONSUMER_GROUP,
                value_deserializer=lambda m: json.loads(m.decode("utf-8")),
            )
            await self.consumer.start()
            logger.info("Kafka consumer started")
            
            self._consumer_task = asyncio.create_task(self._consume_loop())
            
        except Exception as exc:
            logger.error("Failed to start Kafka service (non-fatal): %s", exc)

    async def stop(self) -> None:
        """Stop the Kafka producer and consumer."""
        if self._consumer_task:
            self._consumer_task.cancel()
            try:
                await self._consumer_task
            except asyncio.CancelledError:
                pass
            
        if self.consumer:
            await self.consumer.stop()
            
        if self.producer:
            await self.producer.stop()

    async def publish(self, topic: str, payload: dict[str, Any]) -> bool:
        """Publish an event to a Kafka topic."""
        if not self.producer:
            return False
            
        try:
            await self.producer.send_and_wait(topic, payload)
            return True
        except Exception as exc:
            logger.error("Failed to publish to %s: %s", topic, exc)
            return False

    async def _consume_loop(self) -> None:
        if not self.consumer:
            return
            
        try:
            async for msg in self.consumer:
                topic = msg.topic
                data = msg.value
                logger.debug("Received message from %s", topic)
                
                # Here we would route the message to the appropriate WebSocket session
                # This requires importing the websocket_service, which we'll do dynamically
                # to avoid circular imports.
                try:
                    from app.services.websocket_service import websocket_service
                    # We expect data to have robot_id
                    robot_id = data.get("robot_id")
                    if robot_id:
                        await websocket_service.broadcast(robot_id, {
                            "type": topic,
                            "data": data
                        })
                except Exception as e:
                    logger.error("Error routing Kafka message: %s", e)
                    
        except asyncio.CancelledError:
            logger.info("Kafka consumer loop cancelled")
        except Exception as exc:
            logger.error("Kafka consumer loop error: %s", exc)

kafka_service = KafkaService()
