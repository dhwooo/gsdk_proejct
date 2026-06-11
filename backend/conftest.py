import pytest

from drivers import factory


@pytest.fixture
def device():
    drv = factory.get_device_driver()
    # mock 전용 초기화. 2단계 real driver 도입 시 테스트 데이터 정리 방식으로 교체.
    drv.reset()
    return drv


@pytest.fixture
def biostar(device):
    # device fixture에 의존해 공유 store가 먼저 reset되도록 한다.
    return factory.get_biostar_client()
