"""The order of calls that answers a Claude Code hook event.

``infra`` says what is on disk, ``domain`` what the event asks for and whether it
may go ahead, and each skill that could be meant is verified as ``verify`` does.
"""

import os
from pathlib import Path

from skillsign.domain.claude_code import (
    MAX_HEAD_SIZE,
    FoundCommand,
    FoundSkill,
    HookDecision,
    SkillResult,
    decide_load,
    frontmatter_name,
    main_checkout,
    parse_event,
    pick_skills,
    places_not_loaded,
    search_directories,
    search_places,
)
from skillsign.domain.verify import Trust
from skillsign.infra import claude_code
from skillsign.presentation.edges import Edges
from skillsign.presentation.errors import translated
from skillsign.presentation.verify import verify_skill


def judge_event(
    text: str, *, edges: Edges, trust: Trust, offline: bool, allow: tuple[str, ...]
) -> HookDecision:
    """Return whether what a hook event announces may go ahead.

    It raises SkillSignError when that cannot be decided.
    """
    load = parse_event(text)
    if load is None:
        return HookDecision(allowed=True)

    skills: list[FoundSkill] = []
    commands: list[FoundCommand] = []
    workflows: list[str] = []
    with translated():
        project_dir = claude_code.project_directory()
        home = claude_code.home_directory()
        config_dir = claude_code.config_directory()
        read_through = _main_checkouts(load.cwd, project_dir)
        own = search_places(
            cwd=load.cwd, project_dir=project_dir, home=home, config_dir=config_dir
        )
        unloaded = places_not_loaded(own, read_through)
        places = search_places(
            cwd=load.cwd,
            project_dir=project_dir,
            home=home,
            config_dir=config_dir,
            main_checkouts=tuple(read_through),
        )
        for place in places:
            listed = claude_code.skills_in(
                os.path.join(place, "skills"), limit=MAX_HEAD_SIZE
            )
            skills.extend(
                FoundSkill(
                    directory,
                    path,
                    frontmatter_name(head),
                    vouches=place not in unloaded,
                )
                for directory, path, head in listed
            )
            files = claude_code.command_files_in(
                os.path.join(place, "commands"), limit=MAX_HEAD_SIZE
            )
            commands.extend(
                FoundCommand(place, relative, frontmatter_name(head))
                for relative, head in files
            )
            workflows.extend(
                claude_code.workflow_files_in(os.path.join(place, "workflows"))
            )

    results = []
    for skill in pick_skills(skills, load.name):
        outcome = verify_skill(
            Path(skill.path), edges=edges, trust=trust, offline=offline
        )
        results.append(SkillResult(skill, outcome.result, outcome.details.error))
    return decide_load(
        load,
        results,
        allow=allow,
        searched=skills,
        commands=commands,
        workflows=workflows,
    )


def _main_checkouts(cwd: str, project_dir: str | None) -> dict[str, bool]:
    """Return the main checkout of each linked worktree the directories are in.

    Each says whether Claude Code loads its skills, which it does for a worktree
    that has no ``.claude/skills`` of its own. Links in the directories are also
    followed, since their parents are then other ones.
    """
    written = search_directories(cwd=cwd, project_dir=project_dir)
    followed = search_directories(
        cwd=claude_code.real_path(cwd),
        project_dir=None if project_dir is None else claude_code.real_path(project_dir),
    )
    found: dict[str, bool] = {}
    for directory in dict.fromkeys((*written, *followed)):
        linked = claude_code.linked_worktree(directory)
        if linked is None:
            continue
        common_dir, registered = linked
        main = main_checkout(directory, common_dir=common_dir, registered=registered)
        loaded = not claude_code.has_skills(directory)
        found[main] = found.get(main, False) or loaded
    return found
