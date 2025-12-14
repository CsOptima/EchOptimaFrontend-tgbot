import asyncio
import logging
from dataclasses import dataclass

import aiohttp

import config

@dataclass
class ApiResult:
    variants: list[dict]
    image_url: str | None


class TextProcessorService:
    """Сервис для взаимодействия
    с внешним API"""

    async def process_text(self, text: str) -> ApiResult:
        payload = {
            "source": text,
            "social": config.SOCIAL,
            "club_id": config.CLUB_ID
        }

        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(config.API_URL, json=payload) as response:
                    if response.status != 200:
                        raise Exception(f"API Error: {response.status}")

                    data = await response.json()

                    variants = data.get("about", [])

                    images = data.get("source_images", [])
                    image_url = images[0] if images else None

                    return ApiResult(variants=variants, image_url=image_url)

            except Exception as e:
                logging.error(f"Service Error: {e}")
                raise e

processor = TextProcessorService()