import calendar
from datetime import date, timedelta
import holidays

class CalendarioUtil:
    @staticmethod
    def ultimo_dia_util(ano: int, mes: int, estado: str = None, feriados_extra: list = None) -> date:
        """
        Retorna o último dia útil do mês considerando
        fins de semana e feriados (nacionais + estaduais + extras).

        Args:
            ano (int): ano desejado
            mes (int): mês desejado
            estado (str, opcional): sigla do estado (ex: "SP")
            feriados_extra (list, opcional): lista de feriados adicionais (ex: municipais)
        """
        # nacionais + estaduais
        feriados = holidays.Brazil(years=ano, subdiv=estado)

        # adiciona feriados extras (ex: municipais)
        if feriados_extra:
            for f in feriados_extra:
                feriados[f] = "Feriado extra"

        # último dia do mês
        ultimo_dia = calendar.monthrange(ano, mes)[1]
        data = date(ano, mes, ultimo_dia)

        # retrocede se for fim de semana ou feriado
        while data.weekday() >= 5 or data in feriados:
            data -= timedelta(days=1)

        return data