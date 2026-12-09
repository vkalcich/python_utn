from exceptions.DomainException import ArchivoDemasiadoGrandeException, FormatoNoSoportadoException

# Firma (primeros bytes) de cada formato permitido -> (content-type, extensión)
_FORMATOS = {
    b"\xff\xd8\xff": ("image/jpeg", "jpg"),
    b"\x89PNG\r\n\x1a\n": ("image/png", "png"),
}
_RIFF, _WEBP = b"RIFF", b"WEBP"


def _detectar(contenido: bytes) -> tuple[str, str] | None:
    for firma, formato in _FORMATOS.items():
        if contenido.startswith(firma):
            return formato
    if contenido[:4] == _RIFF and contenido[8:12] == _WEBP:
        return "image/webp", "webp"
    return None


def validarImagen(contenido: bytes, contentType: str | None, maxBytes: int) -> str:
    """Valida tamaño y formato del banner y devuelve la extensión del archivo.
    El formato se verifica por el contenido real (no solo por el content-type que manda
    el cliente, que se puede falsificar renombrando el archivo)."""
    if len(contenido) == 0:
        raise FormatoNoSoportadoException("El archivo está vacío")
    if len(contenido) > maxBytes:
        raise ArchivoDemasiadoGrandeException(
            f"La imagen supera el tamaño máximo de {maxBytes // (1024 * 1024)} MB"
        )
    formato = _detectar(contenido)
    if formato is None:
        raise FormatoNoSoportadoException("Formato no soportado: se aceptan JPG, PNG o WEBP")
    tipoReal, extension = formato
    if contentType and contentType != tipoReal:
        raise FormatoNoSoportadoException(
            f"El contenido del archivo ({tipoReal}) no coincide con el tipo declarado ({contentType})"
        )
    return extension
