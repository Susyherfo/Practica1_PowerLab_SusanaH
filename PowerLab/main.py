from datetime import date
from app_powerlab import Sistema, Sucursal, Instructor, Cliente, Medicion, Ejercicio, Rutina, ClaseGrupal

def mostrar_menu():
    print("\n=== MENÚ PRINCIPAL - POWERLAB ===")
    print("1. Crear sucursal")
    print("2. Registrar instructor en sucursal")
    print("3. Registrar cliente en sucursal")
    print("4. Agregar medición a cliente")
    print("5. Consultar recomendaciones de cliente")
    print("6. Crear ejercicio en sucursal")
    print("7. Asignar rutina a cliente")
    print("8. Crear clase grupal en sucursal")
    print("9. Matricular cliente en clase grupal")
    print("0. Salir")

def seleccionar_sucursal(sistema):
    if not sistema.sucursales:
        print("No hay sucursales registradas.")
        return None
    print("Sucursales disponibles:")
    for i, suc in enumerate(sistema.sucursales, 1):
        print(f"{i}. {suc.codigo} - {suc.provincia}, {suc.canton}")
    opcion = int(input("Seleccione sucursal: "))
    if 1 <= opcion <= len(sistema.sucursales):
        return sistema.sucursales[opcion - 1]
    return None

def leer_fecha(mensaje="Fecha (YYYY,MM,DD): "):
    entrada = input(mensaje)
    try:
        anio, mes, dia = map(int, entrada.split(","))
        return date(anio, mes, dia)
    except Exception:
        print("Formato inválido. Ejemplo correcto: 1995,08,20")
        return leer_fecha(mensaje)

def main():
    sistema = Sistema()
    while True:
        mostrar_menu()
        opcion = input("Seleccione una opción: ")

        if opcion == "1":
            codigo = input("Código sucursal: ")
            prov = input("Provincia: ")
            cant = input("Cantón: ")
            correo = input("Correo: ")
            tel = input("Teléfono: ")
            suc = Sucursal(codigo, prov, cant, correo, tel)
            ok, msg = sistema.agregar_sucursal(suc)
            print(msg)

        elif opcion == "2":
            suc = seleccionar_sucursal(sistema)
            if suc:
                ced = input("Cédula instructor: ")
                nombre = input("Nombre: ")
                tel = input("Teléfono: ")
                correo = input("Correo: ")
                fecha_nac = leer_fecha("Fecha nacimiento instructor (YYYY,MM,DD): ")
                esp = input("Especialidades (separadas por coma): ").split(",")
                instr = Instructor(ced, nombre, tel, correo, fecha_nac, [e.strip() for e in esp])
                suc.agregar_instructor(instr)
                print("Instructor agregado.")

        elif opcion == "3":
            suc = seleccionar_sucursal(sistema)
            if suc:
                ced = input("Cédula cliente: ")
                nombre = input("Nombre: ")
                tel = input("Teléfono: ")
                correo = input("Correo: ")
                sexo = input("Sexo (M/F): ")
                fecha_nac = leer_fecha("Fecha nacimiento cliente (YYYY,MM,DD): ")
                if not suc.instructores:
                    print("No hay instructores en esta sucursal.")
                    continue
                print("Instructores disponibles:")
                for i, ins in enumerate(suc.instructores, 1):
                    print(f"{i}. {ins.nombre}")
                opc = int(input("Seleccione instructor: "))
                instr = suc.instructores[opc - 1]
                cliente = Cliente(ced, nombre, tel, correo, fecha_nac, sexo, date.today(), instr)
                suc.agregar_cliente(cliente)
                print("Cliente agregado.")

        elif opcion == "4":
            suc = seleccionar_sucursal(sistema)
            if suc and suc.clientes:
                for i, cl in enumerate(suc.clientes, 1):
                    print(f"{i}. {cl.nombre}")
                opc = int(input("Seleccione cliente: "))
                cliente = suc.clientes[opc - 1]
                peso = float(input("Peso (kg): "))
                estatura = float(input("Estatura (m): "))
                medicion = Medicion(date.today(), peso, estatura)
                if cliente.agregar_medicion(medicion):
                    print("Medición agregada:", medicion.resumen())
                else:
                    print("El cliente ya tiene 10 mediciones.")

        elif opcion == "5":
            suc = seleccionar_sucursal(sistema)
            if suc and suc.clientes:
                for i, cl in enumerate(suc.clientes, 1):
                    print(f"{i}. {cl.nombre}")
                opc = int(input("Seleccione cliente: "))
                cliente = suc.clientes[opc - 1]
                hace = input("Hace ejercicio? (s/n): ").lower() == "s"
                try:
                    rec = cliente.calcular_recomendaciones(hace)
                    print(f"IMC: {rec['imc']} ({rec['clasificacion']})")
                    print(f"Proteínas: {rec['proteinas_g_min']} - {rec['proteinas_g_max']} g/día")
                    print(f"Vasos de agua (250ml): {rec['vasos_agua_250ml']}")
                except Exception as e:
                    print("Error:", e)

        elif opcion == "6":
            suc = seleccionar_sucursal(sistema)
            if suc:
                nombre = input("Nombre ejercicio: ")
                area = input("Área (pecho_triceps/biceps/piernas/espalda): ")
                desc = input("Descripción: ")
                ej = Ejercicio(nombre, area, desc)
                suc.agregar_ejercicio(ej)
                print("Ejercicio agregado.")

        elif opcion == "7":
            suc = seleccionar_sucursal(sistema)
            if suc and suc.clientes and suc.ejercicios:
                for i, cl in enumerate(suc.clientes, 1):
                    print(f"{i}. {cl.nombre}")
                opc = int(input("Seleccione cliente: "))
                cliente = suc.clientes[opc - 1]
                rutina = Rutina()
                print("Ejercicios disponibles:")
                for i, ej in enumerate(suc.ejercicios, 1):
                    print(f"{i}. {ej.nombre} ({ej.area})")
                indices = input("Seleccione ejercicios (ej: 1,2): ").split(",")
                for idx in indices:
                    ej = suc.ejercicios[int(idx)-1]
                    rutina.ejercicios_por_area[ej.area].append(ej)
                cliente.rutina_actual = rutina
                print("Rutina asignada.")

        elif opcion == "8":
            suc = seleccionar_sucursal(sistema)
            if suc and suc.instructores:
                codigo = input("Código clase: ")
                esp = input("Especialidad: ")
                cap = int(input("Capacidad: "))
                salon = input("Salón: ")
                for i, ins in enumerate(suc.instructores, 1):
                    print(f"{i}. {ins.nombre}")
                opc = int(input("Seleccione instructor: "))
                instr = suc.instructores[opc - 1]
                horario = input("Horario: ")
                clase = ClaseGrupal(codigo, esp, cap, salon, instr, horario)
                ok, msg = suc.crear_clase_grupal(clase)
                print(msg)

        elif opcion == "9":
            suc = seleccionar_sucursal(sistema)
            if suc and suc.clientes and suc.clases_grupales:
                for i, cl in enumerate(suc.clientes, 1):
                    print(f"{i}. {cl.nombre}")
                opc = int(input("Seleccione cliente: "))
                cliente = suc.clientes[opc - 1]
                for j, clg in enumerate(suc.clases_grupales, 1):
                    print(f"{j}. {clg.codigo} - {clg.especialidad}")
                opc2 = int(input("Seleccione clase: "))
                clase = suc.clases_grupales[opc2 - 1]
                ok, msg = cliente.matricular_clase(clase)
                print(msg)

        elif opcion == "0":
            print("¡Gracias por usar PowerLab! 👋")
            break
        else:
            print("Opción inválida.")

if __name__ == "__main__":
    main()
