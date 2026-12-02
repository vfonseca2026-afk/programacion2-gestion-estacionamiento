
# Define qué datos tiene un vehículo y cómo se validan. La idea central
# es que crear un vehiculo ya ejecuta las validaciones. El servicio usa ese objeto
# para buscar y guardar la patente en su forma normalizada.

class Vehiculo:
    """Vehículo y datos de contacto de su responsable."""

    def __init__(self, patente: str, responsable: str, contacto: str):
        self.patente = patente
        self.responsable = responsable
        self.contacto = contacto

    @staticmethod
    def validar_texto(valor: str, campo: str) -> str:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"{campo} no puede estar vacío.")
        return valor.strip()

    @property
    def patente(self) -> str:
        return self.__patente

    @patente.setter
    def patente(self, valor: str) -> None:
        texto = self.validar_texto(valor, "La patente")
        normalizada = texto.upper().replace(" ", "").replace("-", "")

        if not normalizada or not normalizada.isascii() or not normalizada.isalnum():
            raise ValueError("La patente debe contener letras y números.")

        self.__patente = normalizada

    @property
    def responsable(self) -> str:
        return self.__responsable

    @responsable.setter
    def responsable(self, valor: str) -> None:
        self.__responsable = self.validar_texto(valor, "El responsable")

    @property
    def contacto(self) -> str:
        return self.__contacto

    @contacto.setter
    def contacto(self, valor: str) -> None:
        self.__contacto = self.validar_texto(valor, "El contacto")