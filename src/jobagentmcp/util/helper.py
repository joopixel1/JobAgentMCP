def non_null[T](value: T | None, msg: str = "Unexpected None") -> T:
    if value is None:
        raise ValueError(msg)
    return value


def non_empty(value: str, msg: str = "Value cannot be empty") -> str:
    value = value.strip()
    if not value:
        raise ValueError(msg)
    return value


def normalize(company_name: str | None) -> str:
    return (company_name or "").strip().lower()


def blank_to_none(value: str | None) -> str | None:
    if value is None:
        return None
    value = value.strip()
    return value if value else None
