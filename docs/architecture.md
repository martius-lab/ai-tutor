# Architecture

The project is based on the Reflex framework and uses Python as the main programming language.

Frontend: Reflex (generates UI from Python code)

Backend: Python-based, processes requests and evaluates solutions

Database: PostgreSQL


## Pages

Every page has its own folder in `aitutor/pages/`. In this folder, you can find 4 files:
- `__init__.py`: Just for python to recognize this folder as a module
- `page.py`: This file contains the frontend function for the page. Here you need to use decorators to put the navigation bar on top of the page and to define which roles can access the page.
- `components.py`: This file contains all components that are used in the page
- `state.py`: This file contains the backend logic (state) needed for the page

To see how to add a new page to the app, have a look at the following commit. There a new template page was added:
Commit Hash: `83f36d6f44070c84bb0d8affd5577fadb17bad06`

## States
State files contain the functions that are used to process data and handle user
interactions. These functions can be called from the frontend components.

A state usually always has an `on_load()` method that is called when the page is
loaded and therefore can be used to initialize variables.  States derived from
`SessionState` should call `self._global_load()` as a first step in this method.

All public state methods can be directly called from the front end!  Any such function
that returns or modifies any data that requires some permission (being logged in or
having a certain role/permission) needs to be protected with an appropriate decorator
(`state_require_lecture_role`, `state_require_permission`, `state_require_login`, see
`protection.py`).

To keep the state classes readable for everyone, we always order its content in the
following order:
- state variables
- setters for state variables
- on_load function
- @rx.var functions
- regular functions

Information that is needed globally (e.g. the user language) is stored in the SessionState that is located in `aitutor/auth/state.py`. This state also handles the logout process. It has a function `global_load()` that should be called in every pages `on_load()` function to ensure that global data is consistent.

All substates that are derived from `SessionState` are automatically reset upon logout.
State information that should be preserved when the user logs out, needs to be saved in
a State class that does not inherit (directly or indirectly) from `SessionState`.

## Languages

We support multiple languages in the application. To do that, every string that is displayed to the user is stored in the file `language_state.py` in every supported language. To display a string, use the translate functions provided in the `language_state.py` file.

## Database Models
The database models are located in `aitutor/models.py`. Here, every class represents a table in the database. The attributes of the classes represent the columns of the tables.

## Exercise types: classic and level

**Classic exercises** use an exercise prompt and chat history to generate tutor replies;
a separate LLM checks the conversation on request. The flow is implemented in
`aitutor/pages/chat/state.py`.

**Level exercises** separate language processing from learning control. Their flow is:
LLM diagnosis → rule-based validation → saved student model → teaching policy →
LLM-generated feedback and question. The student model stores accepted evidence,
misconceptions, and passed levels per concept. Application rules, not the tutor's wording, determine progression.

In the UI, level exercises are labelled "Level AI", but the code still uses `beta_ai` / `Beta*`:

- `aitutor/pages/lecture_manage_exercises/level_ai_builder_*.py`: PDF-based exercise
  creation and concept review, embedded in Manage Exercises.
- `aitutor/pages/beta_ai_chat/state.py`: Runs the dialogue, saves it, and handles
  concept transitions and submission.
- `aitutor/beta_ai/`: `concept_generation.py` proposes learning goals;
  `diagnosis.py` analyses and validates answers; `student_state.py` updates the saved
  learning state; `policy.py` selects the teaching action; `tutor_turn.py` generates
  the next reply.

Both types use the shared API credentials. Classic exercises use `response_ai_model`
and `check_ai_model`; level exercises use `level_ai_model`. Their exercise and result
models in `aitutor/models.py` are separate. Level exercises additionally store per-turn
traces so diagnosis, validation, and policy decisions can be inspected with the
tools in `aitutor/pages/beta_ai_diagnosis_lab/` and `aitutor/pages/beta_ai_trace_logs/`.

## Privacy Notice
The privacy notice used on the website can be found in `aitutor/pages/legal_infos/datenschutz.md`. If you need to change it, you can edit this file.
A short version of this privacy notice is displayed on the register page. It can be modified in `aitutor/pages/legal_infos/datenschutz_short.md`
