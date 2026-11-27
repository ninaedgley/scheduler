from model.task_definitions import TASKS
from model.tasks import Category


tasks_target_times = {}

tasks_meg = [t for t in TASKS if t.category in [Category.COGNITIVE_TASK_MEG, Category.EYETRACKER_CALIBRATION,Category.LOCALIZER_MEG,Category.VIDEO_GAME]]
tasks_mri = [t for t in TASKS if t.category in [Category.COGNITIVE_TASK_MRI, Category.EYETRACKER_CALIBRATION,Category.LOCALIZER_MRI,Category.VIDEO_GAME]]

tasks_meg_dict = {t.label: t for t in tasks_meg}
tasks_mri_dict = {t.label: t for t in tasks_mri}


# Here define tasks of interest
retained_meg_tasks = ['AI GameStore', 'Baba Is Auto', 'Rush Hour', 'MEG-left-right', 'MEG-button-press', 'MEG-theory-of-mind', 'MEG-visual-search', 'MEG-verbal-working-memory', 'MEG-Reading-Sentences', 'MEG-eye-movements', 'MEG-Mental-Rotation', 'MEG-Intuitive-Physics', 'MEG-movie', 'MEG-ARC', 'MEG-VCS', 'MEG-WCS','MEG-retinotopy', 'EyeTrack Calibration (MEG)', 'Multi-Task Battery: set_a', 'MEG-freeviewing']

retained_mri_tasks = [['ARC', 'VCST', 'WCST', 'Multi-Task Battery: set_a', 'Retinotopy (MRI)', 'AI GameStore','Baba Is Auto', 'Rush Hour', 'EyeTrack Calibration (MRI)']
]

# Specify here the levels/curricula of interest so we can get them all later for scheduling purposes!
retained_levels: dict[str, list[str]] = {
    'AI GameStore': ['-game1', '-game4', '-game7', '-game8'],
    'Rush Hour': ['-all'],
    'Baba Is Auto': ['-all']
}

task_options_meg: dict[str,list[str]] = {
    'MEG-left-right': ['-(defaults)', '-audio'],
    'MEG-retinotopy': ['-(defaults)', '-audio=false -arrows=false']
}

task_options_mri: dict[str,list[str]] = {}

# Games do not have an intrinsic duration, so specify here how long each game should be played (in seconds)
games_allowed_durations: dict[str, int] = {
    'AI GameStore': 600, # Time is measured in seconds here
    'Rush Hour': 600,
    'Baba Is Auto': 900
}


retained_mri_tasks = [['ARC', 'VCST', 'WCST', 'Multi-Task Battery: set_a', 'Retinotopy (MRI)', 'AI GameStore','Baba Is Auto', 'Rush Hour', 'EyeTrack Calibration (MRI)', 'Syllogism']
]


# Specify how many repetitions of each game/task is desired
mri_task_n_repetitions : dict[str, int] = {
    # Games
    'AI GameStore -game1': 3,
    'AI GameStore -game4': 3,
    'AI GameStore -game7': 3,
    'AI GameStore -game8': 3,
    'Baba Is Auto -all': 6,
    'Rush Hour -all': 9,

    # Localizers
    'Retinotopy (MRI)': 6,
    'Multi-Task Battery: set_a': 8,
    # Tasks
    'ARC': 5,
    'WCST': 7,
    'VCST': 0,
    'Syllogism': 5
}

# Specify here the scheduling priority of each game/task (relative to each other)
mri_task_priorities : dict[str, int] = {
    # Games
    'AI GameStore -game1': 2,
    'AI GameStore -game4': 2,
    'AI GameStore -game7': 2,
    'AI GameStore -game8': 2,
    'Baba Is Auto -all': 2,
    'Rush Hour -all': 2,

    # Localizers
    'Retinotopy (MRI)': 1,
    'Multi-Task Battery: set_a': 1,
    # Tasks
    'ARC': 1,
    'WCST': 1,
    'VCST': 0,
    'Syllogism': 1
}



# ======================= NeuroSpin MEG (5 sessions x 2 h) =======================
# Source: FirstWave sheet, tab all_tasks_MEG. Keys are "<task label>" or "<task label> <option>".
GV = "-GMPD3-ABXY-nav"                       # gamepad curricula (check against the MEG button pad)
retained_levels['AI GameStore'] = [f'-game1{GV}', f'-game4{GV}', f'-game7{GV}', f'-game8{GV}']
retained_levels['Rush Hour'] = [f'-all{GV}']
retained_levels['Baba Is Auto'] = [f'-all{GV}']
games_allowed_durations.update({'AI GameStore': 600, 'Rush Hour': 600, 'Baba Is Auto': 600})   # 10 min blocks

# fmri-play switches per game block (game1 and game4 loop so a block lasts its 10 min)
game_params: dict[str, dict] = {
    f'AI GameStore -game1{GV}': {'loop': True},
    f'AI GameStore -game4{GV}': {'loop': True},
}

# Blocks the solver places (total over the 5 sessions)
meg_task_n_repetitions : dict[str, int] = {
    # Games: 5 h = 30 blocks of 10 min
    f'Rush Hour -all{GV}': 9, f'Baba Is Auto -all{GV}': 9,
    f'AI GameStore -game1{GV}': 3, f'AI GameStore -game4{GV}': 3,
    f'AI GameStore -game7{GV}': 3, f'AI GameStore -game8{GV}': 3,
    # Localisers that do not follow a calibration
    'Multi-Task Battery: set_a': 8,      # 8 runs, ~77 min
    'MEG-button-press': 5,               # 1 per session here + 1 after a calibration
    # Cognitive tasks
    'MEG-WCS': 1, 'MEG-VCS': 1, 'MEG-ARC': 2,
}
# Priority only breaks ties in the fair queueing (higher first): games 2, the rest 1
meg_task_priorities : dict[str, int] = {
    f'Rush Hour -all{GV}': 2, f'Baba Is Auto -all{GV}': 2,
    f'AI GameStore -game1{GV}': 2, f'AI GameStore -game4{GV}': 2,
    f'AI GameStore -game7{GV}': 2, f'AI GameStore -game8{GV}': 2,
    'Multi-Task Battery: set_a': 1, 'MEG-button-press': 1,
    'MEG-WCS': 1, 'MEG-VCS': 1, 'MEG-ARC': 1,
}

# After each calibration, one of these, in this order, every session (6 calibrations per session).
# One passive and two active retinotopies per session. If a calibration fails, the
# operator runs active retinotopy after it (switch the block's audio/arrows on in the GUI).
post_calibration: list[str] = [
    'MEG-retinotopy -audio=false -arrows=false',   # passive (explicit: the default differs between builds)
    'MEG-eye-movements',
    'MEG-retinotopy -audio=true -arrows=true',     # active
    'MEG-freeviewing',
    'MEG-retinotopy -audio=true -arrows=true',     # active
    'MEG-button-press',
]
freeviewing_chunks = ['1-8', '9-16', '17-24', '25-32', '33-39']        # 1 per session: each painting once
post_calibration_s = {'MEG-retinotopy': 155, 'MEG-eye-movements': 360, 'MEG-freeviewing': 130, 'MEG-button-press': 145}
task_options_meg['MEG-retinotopy'] = ['-(defaults)', '-audio=true -arrows=true', '-audio=false -arrows=false']

# Blocks every session must have, and blocks fixed to one session (by session number)
mandatory_meg: dict[str, int] = {'MEG-button-press': 1}   # + 1 after a calibration
MTB = 'Multi-Task Battery: set_a'
RH, BABA = f'Rush Hour -all{GV}', f'Baba Is Auto -all{GV}'
pinned_meg: dict[int, dict[str, int]] = {          # session: {block: count}; the solver fills the rest
    1: {'MEG-WCS': 1, 'MEG-VCS': 1, 'MEG-ARC': 1, MTB: 1, RH: 2, BABA: 2},
    2: {'MEG-ARC': 1, MTB: 2, RH: 2, BABA: 2},
    3: {MTB: 2, RH: 2, BABA: 2},
    4: {MTB: 2, RH: 2, BABA: 2},
    5: {MTB: 1, RH: 1, BABA: 1},
}
