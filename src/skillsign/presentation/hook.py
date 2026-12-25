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
    parse_event,
    pick_skills,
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
    with translated():
        places = search_places(
            cwd=load.cwd,
            project_dir=claude_code.project_directory(),
            home=claude_code.home_directory(),
            config_dir=claude_code.config_directory(),
        )
        for place in places:
            listed = claude_code.skills_in(
                os.path.join(place, "skills"), limit=MAX_HEAD_SIZE
            )
            skills.extend(
                FoundSkill(directory, path, frontmatter_name(head))
                for directory, path, head in listed
            )
            files = claude_code.command_files_in(
                os.path.join(place, "commands"), limit=MAX_HEAD_SIZE
            )
            commands.extend(
                FoundCommand(place, relative, frontmatter_name(head))
                for relative, head in files
            )

    results = []
    for skill in pick_skills(skills, load.name):
        outcome = verify_skill(
            Path(skill.path), edges=edges, trust=trust, offline=offline
        )
        results.append(SkillResult(skill, outcome.result, outcome.details.error))
    return decide_load(load, results, allow=allow, searched=skills, commands=commands)
