#!/usr/bin/env python3
"""Pruebas de tools/preguntas.py: se daña una pregunta buena de una forma y el
validador tiene que decirlo. Corren en cada envío (.github/workflows/preguntas.yml).

  python3 tools/test_preguntas.py
"""

from __future__ import annotations

import copy
import json
import shutil
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import preguntas as p  # noqa: E402

DIA = date(2027, 2, 1)


class Banco(unittest.TestCase):
    """Un repositorio de mentira con un algoritmo, una foto y las preguntas de verdad como molde."""

    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.raiz)
        for ruta in ("data/preguntas", "data/calculadoras/imagenes/tiraje_torax.jpg", "data/Adultos/hvda.json", "data/Pediatria/neumoped.json"):
            destino = self.raiz / ruta
            destino.parent.mkdir(parents=True, exist_ok=True)
            (shutil.copytree if (p.RAIZ / ruta).is_dir() else shutil.copy)(p.RAIZ / ruta, destino)
        for f in (self.raiz / "data/preguntas/banco").glob("*.json"):
            if not f.stem.startswith(("0001", "0004")):
                f.unlink()
        self.buena = json.loads((self.raiz / "data/preguntas/banco/0001-bronquiolitis-tiraje.json").read_text("utf-8"))
        self.foto = json.loads((self.raiz / "data/preguntas/banco/0004-ulcera-base-limpia.json").read_text("utf-8"))
        # Las pruebas miran el validador, no en qué estado va cada pregunta.
        for d in (self.buena, self.foto):
            d["estado"] = "borrador"
            d["revision"] = {"escrita_por": "IA", "revisada_por": "", "fecha": "", "repasar_antes_de": "", "dudas": []}

    def errores(self, d: dict) -> str:
        ruta = self.raiz / "data/preguntas/banco" / f"{d['id']}.json"
        ruta.write_text(json.dumps(d, ensure_ascii=False), "utf-8")
        return "\n".join(p.revisar(ruta, self.raiz).errores)

    def falla(self, dice: str, cambiar, molde: dict | None = None):
        d = copy.deepcopy(molde or self.buena)
        cambiar(d)
        self.assertIn(dice, self.errores(d))

    def test_las_buenas_pasan(self):
        self.assertEqual("", self.errores(self.buena))
        self.assertEqual("", self.errores(self.foto))

    def test_opciones(self):
        self.falla("hay 2 correctas", lambda d: d["opciones"][0].update(correcta=True))
        self.falla("hay 0 correctas", lambda d: d["opciones"][1].update(correcta=False))
        self.falla("van cuatro", lambda d: d["opciones"].pop())
        self.falla("porqué: está vacío", lambda d: d["opciones"][2].update(porque=" "))
        self.falla("su porqué va en «explicacion»", lambda d: d["opciones"][1].update(porque="x" * 80))
        self.falla("en ese orden", lambda d: d["opciones"].reverse())
        self.falla("dos dicen lo mismo", lambda d: d["opciones"][3].update(texto=d["opciones"][0]["texto"]))
        self.falla("no va en una opción", lambda d: d["opciones"][3].update(texto="Todas las anteriores"))
        self.falla("mide el doble", lambda d: d["opciones"][3].update(texto="Nada"))

    def test_la_pista_de_la_primera_muestra(self):
        textos = ("Lavado nasal y control en casa", "Hospitalizar y dar soporte", "Salbutamol inhalado y control en casa", "Amoxicilina oral y control en casa")
        self.falla("dicen «casa, control» y la correcta no", lambda d: [o.update(texto=t) for o, t in zip(d["opciones"], textos)])

    def test_textos(self):
        self.falla("enunciado: 481 letras", lambda d: d.update(enunciado="a" * 481))
        self.falla("categoria: es", lambda d: d.update(categoria="Manejo"))
        self.falla("en positivo", lambda d: d.update(pregunta="¿Cuál no es una conducta adecuada?"))
        self.falla("termina en «?»", lambda d: d.update(pregunta="Elige la conducta adecuada."))
        self.falla("palabras antes de responder", lambda d: d.update(enunciado="a b " * 90 + "fin de este caso"))
        self.falla("falta «aprendizaje»", lambda d: d.pop("aprendizaje"))
        self.falla("«perla» no existe", lambda d: d.update(perla="x"))
        self.falla("«tip» no existe", lambda d: d.update(tip="x"))
        self.falla("no se dice «validada»", lambda d: d.update(aprendizaje="Una escala validada sirve para decidir la conducta en la mayoría de los casos."))
        self.falla("igual al del archivo", lambda d: d.update(nivel="internado", id="0001-Bronquiolitis"))

    def test_laboratorios(self):
        self.falla("va en «laboratorios»", lambda d: d["datos"].append({"nombre": "Potasio", "valor": "2,9 mEq/L"}) or d["datos"].pop(0))
        self.falla("va en «laboratorios»", lambda d: d["datos"][0].update(nombre="Hematocrito", valor="45 %"))
        self.falla("laboratorios: una lista de 1 a 6", lambda d: d.update(laboratorios=[{"nombre": "pH", "valor": "7,14"}] * 7))
        self.falla("laboratorios: una lista de 1 a 6", lambda d: d.update(laboratorios=[]))
        self.falla("laboratorios 1: falta «valor»", lambda d: d.update(laboratorios=[{"nombre": "pH"}]))

    def test_la_pista(self):
        self.falla("falta «pista»", lambda d: d.pop("pista"))
        self.falla("sólo está en la respuesta", lambda d: d.update(pista="Con este signo ya no basta el manejo en casa: necesita soporte."))
        self.falla("pista: 12 letras", lambda d: d.update(pista="Mira el caso"))

    def test_mayoria_con_foto(self):
        sin = [p.Informe(f"{n:04d}-x", {"opciones": [{"id": "abcd"[n % 4], "correcta": True}]}) for n in range(8)]
        self.assertIn("sólo 0 de 8 llevan una foto", "\n".join(p.revisar_banco(sin, self.raiz).avisos))

    def test_fuentes(self):
        self.falla("al menos una cita", lambda d: d.update(referencias=[]))
        self.falla("#page=N", lambda d: d["referencias"][0].update(url=d["referencias"][0]["url"].split("#")[0]))
        self.falla("falta «paginas»", lambda d: d["referencias"][0].update(paginas=""))
        self.falla("la cita tiene 2 palabras", lambda d: d["referencias"][0].update(texto="sin antibiótico"))
        self.falla("no empieza por https", lambda d: d["referencias"][0].update(url="http://minsalud.gov.co"))

    def test_algoritmo(self):
        self.falla("no tiene el paso", lambda d: d["aprende_mas"].update(paso="no_existe"))
        self.falla("no existe", lambda d: d["aprende_mas"].update(archivo=p.RAW + "data/Adultos/nada.json"))
        self.falla("no existe", lambda d: d["aprende_mas"].update(archivo=p.RAW + "../../etc/passwd"))
        ruta = self.raiz / "data/Pediatria/neumoped.json"
        ruta.write_text(json.dumps({**json.loads(ruta.read_text("utf-8")), "oculto": True}), "utf-8")
        self.falla("está oculto", lambda d: None)

    def test_imagenes(self):
        def im(**k):
            return lambda d: d["imagenes"][0].update(k)

        def cred(**k):
            return lambda d: d["imagenes"][0]["credito"].update(k)

        for lic in ("CC BY-SA 4.0", "CC BY-NC 4.0", "CC BY-ND 4.0", "Todos los derechos reservados"):
            self.falla("no sirve", cred(licencia=lic), self.foto)
        self.falla("crédito: falta «autor»", cred(autor=""), self.foto)
        self.falla("daría la respuesta", cred(cambios="recortada y rotulada en español"), self.foto)
        self.falla("que es de la respuesta", im(alt="Úlcera que se trata con dieta normal"), self.foto)
        self.falla("«proporcion» es 2", im(proporcion=2), self.foto)
        self.falla("no es la raw", im(url="https://upload.wikimedia.org/x.jpg"), self.foto)
        self.falla("no existe data/preguntas", im(url=p.RAW + "data/preguntas/imagenes/nada.jpg"), self.foto)
        (self.raiz / "data/preguntas/imagenes/rota.jpg").write_text("<html>404</html>", "utf-8")
        self.falla("no abre como JPG", im(url=p.RAW + "data/preguntas/imagenes/rota.jpg"), self.foto)
        self.falla("no está en creditos.json", im(url=p.RAW + "data/preguntas/imagenes/rota.jpg"), self.foto)
        banco = p.revisar_banco([p.revisar(r, self.raiz) for r in (self.raiz / "data/preguntas/banco").glob("*.json")], self.raiz)
        self.assertIn("rota.jpg no tiene crédito", "\n".join(banco.errores))

    def test_revision(self):
        ayer = (p.hoy() - timedelta(days=1)).isoformat()
        firma = {"escrita_por": "IA", "revisada_por": "Dra. Prueba", "fecha": ayer, "repasar_antes_de": (p.hoy() + timedelta(days=180)).isoformat()}

        def con(**k):
            return lambda d: d.update(estado="revisada", revision={**firma, **k})

        d = copy.deepcopy(self.buena)
        con()(d)
        self.assertEqual("", self.errores(d))
        self.falla("lleva el nombre", con(revisada_por=""))
        self.falla("quedan dudas", con(dudas=["¿Será?"]))
        self.falla("«fecha» es el día", con(fecha=(p.hoy() + timedelta(days=3)).isoformat()))
        self.falla("no más de un año", con(repasar_antes_de="2099-01-01"))
        self.falla("sigue en borrador", lambda d: d["revision"].update(revisada_por="Dra. Prueba"))

    def test_llave_repetida(self):
        ruta = self.raiz / "data/preguntas/banco/0001-bronquiolitis-tiraje.json"
        ruta.write_text('{"tema": "una", "tema": "otra"}', "utf-8")
        self.assertIn("llaves repetidas: tema", "\n".join(p.revisar(ruta, self.raiz).errores))

    def test_letras_repartidas(self):
        iguales = [p.Informe(f"{n:04d}-x", {"opciones": [{"id": "b", "correcta": True}]}) for n in range(8)]
        self.assertIn("la «b» es la correcta en 8 de 8", "\n".join(p.revisar_banco(iguales, self.raiz).errores))


class Calendario(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.raiz)
        (self.raiz / "data/preguntas").mkdir(parents=True)
        self.infs = [p.Informe(f"{n:04d}-x", {
            "estado": "revisada", "tema": f"Tema {n}", "revision": {"repasar_antes_de": "2027-12-31"},
            "opciones": [{"id": "abcd"[n % 4], "correcta": True}]}) for n in range(30)]

    def mirar(self, dias, reserva=(), crudo=None, retiradas=None) -> p.Informe:
        ruta = self.raiz / "data/preguntas/calendario.json"
        ruta.write_text(crudo or json.dumps({"version": 1, "dias": dias, "reserva": list(reserva), **({} if retiradas is None else {"retiradas": retiradas})}), "utf-8")
        return p.revisar_calendario(self.infs, self.raiz, DIA)[0]

    def dias(self, n, salto=()):
        return {(DIA + timedelta(days=i)).isoformat(): f"{i:04d}-x" for i in range(n) if i not in salto}

    def test_bueno_y_vacio(self):
        for dias in ({}, self.dias(20)):
            c = self.mirar(dias)
            self.assertEqual(([], []), (c.errores, c.avisos))

    def test_sin_revisar(self):
        self.infs[3].datos["estado"] = "borrador"
        self.assertIn("sólo se programa una revisada", "\n".join(self.mirar(self.dias(20)).errores))
        self.assertIn("reserva: 0003-x está en borrador", "\n".join(self.mirar({}, ["0003-x"]).errores))

    def test_fecha_repetida(self):
        crudo = '{"version": 1, "reserva": [], "dias": {"2027-02-01": "0000-x", "2027-02-01": "0001-x"}}'
        self.assertIn("la fecha 2027-02-01 está repetida", "\n".join(self.mirar({}, crudo=crudo).errores))

    def test_otros(self):
        self.assertIn("no es una fecha", "\n".join(self.mirar({"2027-02-30": "0000-x"}).errores))
        self.assertIn("no existe la pregunta", "\n".join(self.mirar({"2027-02-01": "9999-x"}).errores))
        self.assertIn("sale 2 veces", "\n".join(self.mirar(self.dias(20), ["0004-x"]).errores))
        self.infs[2].datos["revision"]["repasar_antes_de"] = "2027-02-02"
        self.assertIn("se debía repasar", "\n".join(self.mirar(self.dias(20)).errores))

    def test_hueco(self):
        self.assertIn("2027-02-06 no tiene pregunta y no hay reserva", "\n".join(self.mirar(self.dias(20, salto=(5,))).errores))
        c = self.mirar(self.dias(20, salto=(5,)), ["0025-x"])
        self.assertEqual([], c.errores)
        self.assertIn("la cubre la reserva", "\n".join(c.avisos))

    def test_pocos_dias(self):
        self.assertIn("quedan 13 días", "\n".join(self.mirar(self.dias(13)).avisos))
        self.assertEqual([], self.mirar(self.dias(14)).avisos)
        # Si se acabó del todo también avisa: queda la fecha pasada, no un calendario vacío.
        self.assertIn("quedan 0 días", "\n".join(self.mirar({"2027-01-20": "0001-x"}).avisos))

    def test_lo_publicado_no_se_reescribe(self):
        self.infs[1].datos["estado"] = "retirada"
        self.assertEqual([], self.mirar({"2027-01-20": "0001-x"}, retiradas=["0001-x"]).errores)
        self.assertIn("sólo se programa", "\n".join(self.mirar({"2027-02-20": "0001-x"}, retiradas=["0001-x"]).errores))

    def test_retiradas(self):
        self.assertIn("0002-x no está retirada en el banco", "\n".join(self.mirar({}, retiradas=["0002-x"]).errores))
        self.infs[2].datos["estado"] = "retirada"
        self.assertIn("falta 0002-x en «retiradas»", "\n".join(self.mirar({}).errores))
        self.assertEqual([], self.mirar({}, retiradas=["0002-x"]).errores)

    def test_misma_letra(self):
        for i in self.infs[:4]:
            i.datos["opciones"][0]["id"] = "b"
        self.assertIn("cuatro seguidas", "\n".join(self.mirar(self.dias(20)).errores))


if __name__ == "__main__":
    unittest.main()
