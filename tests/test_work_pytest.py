import asyncio


async def test_async_work():
    """Тест: проверка работы pytest для асинхронного теста."""
    total = sum(i for i in range(5) if i % 2 == 0)
    await asyncio.sleep(0.1)
    assert total == 6


def test_sync_work():
    """Тест: проверка работы pytest для синхронного теста."""
    total = sum(i for i in range(5) if i % 2 == 0)
    assert total == 6