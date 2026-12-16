from nicegui import ui
from ..components import top_bar
import asyncio
from ..functions.config_save import ConfigSaver
import json
from datetime import datetime
from importlib.metadata import version
import tomllib
from urllib.request import urlopen

config_saver = ConfigSaver()
GITHUB_PYPROJECT_URL = (
    "https://raw.githubusercontent.com/RajHarsor/WHADE-RCT-2026-2027-/main/pyproject.toml"
)


def get_github_version():
    with urlopen(GITHUB_PYPROJECT_URL, timeout=5) as response:
        return tomllib.loads(response.read().decode())["project"]["version"]


async def show_update_status(status_label, current_version):
    try:
        github_version = await asyncio.to_thread(get_github_version)
    except (OSError, UnicodeDecodeError, KeyError, tomllib.TOMLDecodeError) as error:
        status_label.set_text(
            f"Version {current_version} · Update status unavailable: {error}"
        )
        return

    if current_version != github_version:
        status_label.set_text(
            f"Version {current_version} · Update required (GitHub: {github_version})"
        )
    else:
        status_label.set_text(f"Current Version {current_version} · Up to date")

@ui.page('/')
def home_page():
    top_bar.top_bar("WHADE RCT Management Dashboard")
    current_version = version("whade-rct-2026-2027")
    version_status = ui.label(f"Version {current_version} · Checking for updates").classes(
        'w-full text-center text-sm text-gray-500'
    )
    ui.timer(
        0,
        lambda: asyncio.create_task(show_update_status(version_status, current_version)),
        once=True,
    )
    
    with ui.row().classes('justify-center w-full'):
        # Phase 1
        with ui.card().classes('w-1/4'):
            with ui.row().classes('w-full justify-center items-center gap-4'):
                phase1_light = ui.icon('fiber_manual_record', size='3em').classes('text-red')
                ui.label("Phase 1").classes('text-h6')
            ui.button("Configure", on_click=lambda: ui.navigate.to('/phase1')).classes('w-full')
        ui.icon('arrow_forward').classes('text-6xl self-center')
        # Phase 2
        with ui.card().classes('w-1/4'):
            with ui.row().classes('w-full justify-center items-center gap-4'):
                phase2_light = ui.icon('fiber_manual_record', size='3em').classes('text-red')
                ui.label("Phase 2").classes('text-h6')
            ui.button("Configure", on_click=lambda: ui.navigate.to('/phase2')).classes('w-full')
        ui.icon('arrow_forward').classes('text-6xl self-center')
        # Phase 3
        with ui.card().classes('w-1/4'):
            with ui.row().classes('w-full justify-center items-center gap-4'):
                phase3_light = ui.icon('fiber_manual_record', size='3em').classes('text-red')
                ui.label("Phase 3").classes('text-h6')
            ui.button("Configure", on_click=lambda: ui.navigate.to('/phase3')).classes('w-full')
    
    ui.timer(0, lambda: asyncio.create_task(blinking_indicator([phase1_light, phase2_light, phase3_light])), once=True)

async def blinking_indicator(indicators):
    phase1_config_file_exists = config_saver.check_if_phase_config_exists(
                'phase1',
                'phase1_configuration.json',
            )
    
    if phase1_config_file_exists:
        print("Phase 1 configuration file exists. Fetching start date...")
        response = config_saver.get_config_from_s3('phase1', 'phase1_configuration.json')
        config = json.loads(response)
        start_date = config['start_date']
        start_date_obj = datetime.strptime(start_date, '%Y-%m-%d')
        current_date = datetime.now().date()

    while True:
        if phase1_config_file_exists:
            if current_date >= start_date_obj.date():
                #green
                indicators[0].classes('text-green', remove='text-red text-transparent')
                await asyncio.sleep(1)
                indicators[0].classes('text-transparent', remove='text-green')
                await asyncio.sleep(1)
            else:
                #yellow
                indicators[0].classes('text-yellow', remove='text-red text-transparent')
                await asyncio.sleep(1)
                indicators[0].classes('text-transparent', remove='text-yellow')
                await asyncio.sleep(1)
        else:
            #red
            indicators[0].classes('text-red', remove='text-transparent')
            await asyncio.sleep(1)
            indicators[0].classes('text-transparent', remove='text-red')
            await asyncio.sleep(1)

        # for indicator in indicators:
        #     indicator.classes('text-transparent', remove='text-red')
        # await asyncio.sleep(1)
        
        # for indicator in indicators:
        #     indicator.classes('text-red', remove='text-transparent')
        # await asyncio.sleep(1)