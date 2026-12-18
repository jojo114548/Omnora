

import re


def normalizar_cpf(cpf):
    if not isinstance(cpf, str):
        raise ValueError("CPF inválido.")

    cpf = re.sub(r"\D", "", cpf)

    if len(cpf) != 11:
        raise ValueError("O CPF deve conter 11 dígitos.")

    if cpf == cpf[0] * 11:
        raise ValueError("CPF inválido.")

    soma = sum(
        int(cpf[i]) * (10 - i)
        for i in range(9)
    )

    resto = (soma * 10) % 11
    primeiro_digito = 0 if resto == 10 else resto

    if primeiro_digito != int(cpf[9]):
        raise ValueError("CPF inválido.")

    soma = sum(
        int(cpf[i]) * (11 - i)
        for i in range(10)
    )

    resto = (soma * 10) % 11
    segundo_digito = 0 if resto == 10 else resto

    if segundo_digito != int(cpf[10]):
        raise ValueError("CPF inválido.")

    return cpf


def validar_cpf(cpf):
    try:
        normalizar_cpf(cpf)
        return True
    except (ValueError, TypeError):
        return False

