from .utils import parse_key, get_task_durations_and_budgets,compute_and_print_time_shares, print_schedule, schedule_to_tasks, print_task_sequence
from .rules import schedule
from .task_specs import meg_task_n_repetitions, meg_task_priorities, games_allowed_durations, retained_levels, task_options_meg, tasks_meg_dict
from .task_specs import game_params, post_calibration, post_calibration_s, freeviewing_chunks, mandatory_meg, pinned_meg
from .task_specs import mri_task_n_repetitions, mri_task_priorities, games_allowed_durations, retained_levels, task_options_mri, tasks_mri_dict
from adapters.fmri_gym import SessionScripts
from model import task_definitions as td
from model.session import Session
from pathlib import Path
from .utils import print_task_sequence, export_task_sequence, schedule_to_tasks_neurospin

if __name__ == "__main__":
    # NeuroSpin MEG: 5 sessions of 2 h; a calibration (3 min) every 20 min, each followed by a
    # localiser from post_calibration (task_specs.py). The solver sees the pair as one "CAL" slot.
    session_budget = 120*60
    n_sessions = 5
    calibration_time = 3*60
    post_cal_mean = sum(post_calibration_s[parse_key(k)[0]] for k in post_calibration) / len(post_calibration)
    cal_slot = round(calibration_time + post_cal_mean)          # calibration + its localiser, on average
    n_calib = 6                                                 # one every 20 min, the opening one included
    calibration_spacing = 20*60 - cal_slot                      # end of a slot to the start of the next
    TYPE = "MEG"
    writeout = True
    writePath = str(Path("~/Projects/scheduler/templates/neurospin").expanduser()) + "/"

    if TYPE == "MRI":
        mri_task_target_budget, mri_task_individual_durations, mri_task_types = get_task_durations_and_budgets(retained_levels, task_options_mri, mri_task_priorities, mri_task_n_repetitions, games_allowed_durations,tasks_mri_dict)
    
        compute_and_print_time_shares(session_budget, n_sessions, calibration_time, mri_task_target_budget, mri_task_n_repetitions,mri_task_types)
            
        # Schedule according to all specs the sessions
        sessions, remaining = schedule(mri_task_individual_durations, mri_task_n_repetitions, mri_task_priorities,mri_task_types, n_sessions = n_sessions, time_budget_per_session=session_budget, n_calib_per_session=5, calib_time_spacing = calibration_spacing, mandatory_min_repetitions_per_session={}, is_mri=True, exempt_from_fmap=[])
        print_schedule(sessions, mri_task_individual_durations)    
    elif TYPE == "MEG":
        meg_task_target_budget, meg_task_individual_durations, meg_task_types = get_task_durations_and_budgets(retained_levels, task_options_meg, meg_task_priorities, meg_task_n_repetitions, games_allowed_durations,tasks_meg_dict)
        compute_and_print_time_shares(session_budget, n_sessions, cal_slot, meg_task_target_budget, meg_task_n_repetitions,meg_task_types)
        sessions, remaining = schedule(meg_task_individual_durations, meg_task_n_repetitions, meg_task_priorities, meg_task_types,
                                       n_sessions=n_sessions, time_budget_per_session=session_budget,
                                       n_calib_per_session=n_calib, calib_time_spacing=calibration_spacing,
                                       calib_duration=cal_slot, mandatory_min_repetitions_per_session=mandatory_meg,
                                       pinned=pinned_meg, is_mri=False, exempt_from_fmap=[])
        print_schedule(sessions, meg_task_individual_durations, calib_duration=cal_slot)
        task_sequence = schedule_to_tasks_neurospin(sessions, tasks_meg_dict, "EyeTrack Calibration (MEG)", calibration_time,
                                                    games_allowed_durations, game_params, post_calibration,
                                                    post_calibration_s, freeviewing_chunks,
                                                    durations=meg_task_individual_durations)
        print_task_sequence(task_sequence)
        Path(writePath).mkdir(parents=True, exist_ok=True)

        if writeout:
            export_task_sequence(task_sequence, writePath, "sub-template")
        #print_task_sequence(task_sequence)
        