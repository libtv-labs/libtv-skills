#!/usr/bin/env python3
"""切换当前 accessKey 绑定的项目：POST /openapi/session/change-project"""

import argparse
import json
import sys
import os


def main():
    parser = argparse.ArgumentParser(
        description="更改当前绑定项目（接口返回新的项目 UUID）",
        epilog="当前接口不支持指定已有项目 ID。执行无参数命令会发起项目操作。",
        allow_abbrev=False,
    )
    # Parse help and invalid arguments before loading API dependencies.
    parser.parse_args()

    sys.path.insert(0, os.path.dirname(__file__))
    from _common import change_project, build_project_url

    data = change_project()
    project_uuid = data.get("projectUuid", "")

    if not project_uuid:
        print("错误：未返回 projectUuid", file=sys.stderr)
        sys.exit(1)

    project_url = build_project_url(project_uuid)
    out = {
        "projectUuid": project_uuid,
        "projectUrl": project_url,
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
