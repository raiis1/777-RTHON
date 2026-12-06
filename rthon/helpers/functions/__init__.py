from .utils import *
for _m in ('findquote', 'ialivetext', 'imgtools', 'nekos', 'functions', 'jikan', 'utube', 'vidtools'):
    try:
        _mod = __import__(f'{__name__}.{_m}', fromlist=['*'])
        for _k in dir(_mod):
            if not _k.startswith('_'): globals()[_k] = getattr(_mod, _k)
    except Exception:
        pass
