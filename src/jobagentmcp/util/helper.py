def nn[T](value: T | None, msg: str = "Unexpected None") -> T:
    if value is None:
        raise ValueError(msg)
    return value
