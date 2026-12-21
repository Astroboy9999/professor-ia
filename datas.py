from datetime import datetime, timezone
from zoneinfo import ZoneInfo


FUSO_BRASILIA = ZoneInfo("America/Sao_Paulo")


def converter_data_brasilia(valor):
    if not isinstance(valor, str):
        return None

    try:
        data = datetime.fromisoformat(
            valor.replace("Z", "+00:00")
        )

        if data.tzinfo is None:
            data = data.replace(tzinfo=timezone.utc)

        return data.astimezone(FUSO_BRASILIA)

    except (ValueError, OverflowError):
        return None


def data_brasilia(valor):
    data = converter_data_brasilia(valor)

    if data is None:
        return None

    return data.date()


def formatar_data_brasilia(valor, incluir_hora=False):
    data = converter_data_brasilia(valor)

    if data is None:
        return "Data indisponível"

    if incluir_hora:
        return data.strftime("%d/%m/%Y às %H:%M")

    return data.strftime("%d/%m/%Y")
