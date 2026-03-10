#!/usr/bin/env python3
import requests
from config import API_KEY

API_URL = "https://api.linear.app/graphql"
headers = {"Authorization": API_KEY, "Content-Type": "application/json"}

def graphql(query, variables=None):
    r = requests.post(API_URL, json={"query": query, "variables": variables}, headers=headers)
    return r.json()

def get_team_id():
    data = graphql("query { teams { nodes { id name } } }")
    for team in data["data"]["teams"]["nodes"]:
        if team["name"] == "Robot_VLN":
            return team["id"]

def create_issue(team_id, title, priority, parent_id=None):
    mutation = """
    mutation($teamId: String!, $title: String!, $priority: Int, $parentId: String) {
      issueCreate(input: {teamId: $teamId, title: $title, priority: $priority, parentId: $parentId}) {
        issue { id identifier title }
      }
    }
    """
    result = graphql(mutation, {"teamId": team_id, "title": title, "priority": priority, "parentId": parent_id})
    return result["data"]["issueCreate"]["issue"]

team_id = get_team_id()
print(f"Team ID: {team_id}")

# Priority: 0=None, 1=Urgent, 2=High, 3=Medium, 4=Low
epics = [
    ("架构与路线决策", [
        ("明确6月30日里程碑需完成的具体能力项", 0),
        ("审查并确认架构文档中的技术路线阶段规划", 0),
        ("确认「独立原子能力线 vs 统一模型」的架构决策", 0),
        ("对架构文档中的六条架构决策逐条给出建议（是/否）", 0),
        ("审查能力分层设计是否完整", 0),
        ("对照架构目标，逐项核查优先搜索、候选点等功能是否已在现有系统中实现", 0),
    ]),
    ("核心技术方向", [
        ("推进连续多步决策（多尺度时序决策）方案设计，废弃单步阻塞式决策", 1),
        ("导航规划侧明确速度自适应需求", 1),
        ("持续向团队内外澄清 VLN 与 VLA 的概念边界，避免混淆", 2),
        ("对 VLN vs VLA 技术对比表格进行审查，确认内容准确性并质疑不合理结论", 0),
    ]),
    ("感知与深度估计方向", [
        ("调研并确定高质量深度估计模型", 1),
        ("联系 RK 厂商评估纯视觉深度恢复模块", 2),
    ]),
    ("多视角导航 & VLN 相关调研", [
        ("使用 Deep Research 调研多视角导航方案", 1),
        ("提交相关论文至 DeepResearch 总结导航趋势并与现有分析对比（Fork 分支）", 2),
    ]),
    ("模型与能力评测", [
        ("对比测试 Qwen3.5 4B 与 Qwen3 8B 的实际能力表现（补充刁钻测试案例，完善测试方案体系）", 1),
    ]),
    ("人力", [
        ("启动高校实习生招募", 2),
    ]),
]

for epic_title, tasks in epics:
    epic = create_issue(team_id, epic_title, 2)
    print(f"✓ Epic: {epic['identifier']} - {epic['title']}")
    for task_title, priority in tasks:
        task = create_issue(team_id, task_title, priority, epic["id"])
        print(f"  ✓ {task['identifier']} - {task['title']}")
