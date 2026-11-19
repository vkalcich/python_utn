from dto.VentaDTO import VentaDto

class VentaService:

    def vender(self, venta: VentaDto):
        print("ventaService")
        print(venta)