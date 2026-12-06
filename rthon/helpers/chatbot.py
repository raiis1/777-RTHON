try:
    import randomstuff
except ImportError:
    randomstuff = None
from ..Config import Config
rs_client = randomstuff.AsyncClient(api_key=Config.RANDOM_STUFF_API_KEY, version='4') if (randomstuff and Config.RANDOM_STUFF_API_KEY) else None
