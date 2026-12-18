"""Converte a mesa geométrica dos quatro peões em um projeto Bambu Studio A2L.

Usa somente perfis de fábrica da instalação macOS. O segundo processo da CLI
reabre uma cópia sem opções de perfil. Só o 3MF editável, sem trajetórias
fatiadas, sai da pasta temporária.
"""

import argparse
import json
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "site/universal/01-peoes.3mf"
OUTPUT = ROOT / "site/mesas/01-peoes.3mf"
TEMP = ROOT / ".work/bambu-cli"
APPLICATION = Path("/Applications/BambuStudio.app/Contents")
MACHINE = "Bambu Lab A2L 0.4 nozzle"
PROCESS = "0.12mm High Quality @BBL A2L"
FILAMENT = "Generic PETG @BBL A2L"
OPTIONS = {
    "curr_bed_type": "Textured PEI Plate",
    "enable_support": "1",
    "support_type": "tree(auto)",
    "support_threshold_angle": "20",
    "support_on_build_plate_only": "0",
    "support_critical_regions_only": "0",
    "support_remove_small_overhang": "1",
}
SETTINGS = "Metadata/project_settings.config"
PEOES = {"heloisa", "gustavo", "luna", "ricardo"}


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def preset(folder, name):
    """A CLI precisa receber cada perfil completo, resolvendo também os templates."""
    here = json.loads((folder / (name + ".json")).read_text(encoding="utf8"))
    merged = preset(folder, here.pop("inherits")) if "inherits" in here else {}
    for include in here.pop("include", []):
        merged.update(preset(folder, include))
    return merged | here


def write_profiles(contents, directory):
    profiles = contents / "Resources/profiles/BBL"
    machine = preset(profiles / "machine", MACHINE)
    process = preset(profiles / "process", PROCESS)
    filament = preset(profiles / "filament", FILAMENT)
    require(machine["printable_area"] == ["0x0", "330x0", "330x320", "0x320"], "Área inesperada")
    require(
        MACHINE in process["compatible_printers"] and MACHINE in filament["compatible_printers"],
        "Os perfis da instalação não são compatíveis",
    )
    process.update(OPTIONS)
    filament["filament_colour"] = ["#85ABC6"]
    for name, data in (("machine", machine), ("process", process), ("filament", filament)):
        (directory / (name + ".json")).write_text(json.dumps(data), encoding="utf8")
    return machine


def centered_copy(source, target):
    """Translada o conjunto, preservando espaçamentos, malhas, orientações e alturas."""
    with ZipFile(source) as original, ZipFile(target, "w", compression=ZIP_DEFLATED) as out:
        names = {"3D/3dmodel.model", "[Content_Types].xml", "_rels/.rels"}
        require(set(original.namelist()) == names, "Use como entrada o 3MF geométrico de scripts/mesas.py")
        xml = original.read("3D/3dmodel.model")
        pattern = rb'transform="1 0 0 0 1 0 0 0 1 ([\d.]+) ([\d.]+) 0"'
        poses = [(float(x), float(y)) for x, y in re.findall(pattern, xml)]
        require(len(poses) == 4, "São necessários quatro peões em pé")
        dx = 165 - sum(x for x, _ in poses) / 4
        dy = 160 - sum(y for _, y in poses) / 4

        def place(match):
            x = float(match[1]) + dx
            y = float(match[2]) + dy
            return f'transform="1 0 0 0 1 0 0 0 1 {x:g} {y:g} 0"'.encode()

        out.writestr("3D/3dmodel.model", re.sub(pattern, place, xml))
        for part in ("[Content_Types].xml", "_rels/.rels"):
            out.writestr(part, original.read(part))
    return [(x + dx, y + dy) for x, y in poses]


def cli(binary, work, stage, args):
    output = work / stage
    output.mkdir()
    command = [
        str(binary),
        "--debug",
        "3",
        "--datadir",
        str(output / "data"),
        "--outputdir",
        str(output),
        *args,
    ]
    run = subprocess.run(
        command,
        cwd=work,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=600,
        check=False,
    )
    report = output / "result.json"
    if run.returncode or not report.exists():
        raise RuntimeError(run.stdout[-3000:])
    status = json.loads(report.read_text(encoding="utf8"))
    require(status["return_code"] == 0, status.get("error_string", "Erro de fatiamento"))
    return output, status, run.stdout


def check_metadata(data, machine):
    expected = {
        "printer_settings_id": MACHINE,
        "print_settings_id": PROCESS,
        "filament_settings_id": [FILAMENT],
        "filament_type": ["PETG"],
        "nozzle_diameter": ["0.4"],
        "layer_height": "0.12",
        **OPTIONS,
    }
    for key, value in expected.items():
        require(data.get(key) == value, f"Configuração inesperada para {key}")
    for key in ("machine_start_gcode", "machine_end_gcode"):
        require(data[key] == machine[key], f"Template de fábrica divergente em {key}")


def prepare_project(exported, project, machine, poses):
    with ZipFile(exported) as raw, ZipFile(project, "w", compression=ZIP_DEFLATED) as archive:
        tree = ET.fromstring(raw.read("3D/3dmodel.model"))
        entries = tree.findall("{*}build/{*}item")
        actual = [tuple(map(float, item.attrib["transform"].split()[9:11])) for item in entries]
        require(actual == poses, "A CLI alterou a posição de um peão")
        for file in raw.namelist():
            require(".gcode" not in file.lower(), "O arquivo contém trajetórias de impressão")
            content = raw.read(file)
            if file == SETTINGS:
                data = json.loads(content)
                check_metadata(data, machine)
                # O editor desktop mantém esta alteração ao reconciliar o
                # processo salvo com o preset instalado na próxima abertura.
                data["different_settings_to_system"] = ["enable_support", "", ""]
                content = json.dumps(data, ensure_ascii=False, indent=4).encode()
            if not file.endswith(".png"):
                require(
                    not any(path in content for path in (b"/Users/", b"/Volumes/", b"/home/")),
                    f"Caminho local encontrado em {file}",
                )
            archive.writestr(file, content)


def validate(binary, work, project):
    test = work / "teste.3mf"
    shutil.copyfile(project, test)
    directory, result, log = cli(binary, work, "validacao", ["--slice", "0", test.name])
    (plate,) = result["sliced_plates"]
    require(not plate["warning_message"], plate["warning_message"])
    objects = plate["objects"]
    require(len(objects) == 4 and {obj["name"] for obj in objects} == PEOES, "Peões incompletos")
    require(all(abs(obj["bbox"]["z"]) < 0.001 for obj in objects), "Peão fora do plano")
    (usage,) = plate["filaments"]
    times = plate["feature_type_times"]
    for kind in ("Support", "Support interface"):
        require(times.get(kind, 0) > 0, f"Ausência de {kind} no fatiamento")
    gc = (directory / "plate_1.gcode").read_text(encoding="utf8")
    for key, value in OPTIONS.items():
        require(f"; {key} = {value}\n" in gc, f"O fatiador alterou {key}")
    require("; FEATURE: Support\n" in gc and "; EXECUTABLE_BLOCK_END" in gc, "Fatiamento incompleto")
    print(f"4 peões, sem avisos na mesa. PETG estimado em {usage['total_used_g']:.2f} g.")
    for line in gc.splitlines()[:10]:
        if "estimated time" in line or "layer number" in line:
            print(line)
    for line in log.splitlines():
        if "[error]" in line:
            print("Diagnóstico da CLI", line.split("[error]")[-1].strip())


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--source", type=Path, default=SOURCE, help="Mesa 3MF geométrica")
    args.add_argument("--output", type=Path, default=OUTPUT, help="Projeto Bambu Studio editável")
    args.add_argument("--contents", type=Path, default=APPLICATION, help="Pasta Contents do Bambu Studio")
    opt = args.parse_args()
    binary = opt.contents.resolve() / "MacOS/BambuStudio"
    require(opt.source.resolve() != opt.output.resolve(), "Preserve o 3MF geométrico de origem")
    require(opt.output.suffix.lower() == ".3mf", "Escolha um destino 3MF")
    TEMP.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=TEMP) as folder:
        work = Path(folder)
        machine = write_profiles(opt.contents, work)
        centered = work / "01-peoes.3mf"
        poses = centered_copy(opt.source, centered)
        output, _, _ = cli(
            binary,
            work,
            "projeto",
            [
                "--load-settings",
                "machine.json;process.json",
                "--load-filaments",
                "filament.json",
                "--arrange",
                "0",
                "--orient",
                "0",
                "--export-3mf",
                "mesa.3mf",
                centered.name,
            ],
        )
        project = work / "projeto.3mf"
        prepare_project(output / "mesa.3mf", project, machine, poses)
        validate(binary, work, project)
        opt.output.parent.mkdir(exist_ok=True, parents=True)
        shutil.move(project, opt.output)
        print(opt.output)


if __name__ == "__main__":
    main()
