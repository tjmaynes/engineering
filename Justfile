set shell := ["bash", "-eu", "-c"]

check: test

test:
    uvx --from pytest==8.4.2 --with copier==9.11.3 pytest -q

render destination project_name:
    uvx --from copier==9.11.3 copier copy --defaults --data "project_name={{project_name}}" . "{{destination}}"
