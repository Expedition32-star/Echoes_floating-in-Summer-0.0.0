#=== 游戏逻辑：移动、碰撞、奖励 ===
import config
import random
from config import ECHO_FRAGMENTS
from game.utils import get_civilization


class GameState:
    def __init__(self, two_player=False):
        self.two_player = two_player

        # ========= 玩家 A (始终存在) =========
        self.player_pos = [0, 0]
        self.player_hp = config.PLAYER_HP
        self.weapon_bonus = 0
        self.collected_echoes = []
        self.left_steps = config.MAX_STEPS
        self.last_event = None

        # ========= 玩家 B (仅双人模式) =========
        self.player_B_pos = [0, config.GRID_SIZE - 1]
        self.player_B_hp = config.PLAYER_HP
        self.player_B_weapon_bonus = 0
        self.player_B_collected_echoes = []
        self.player_B_left_steps = config.MAX_STEPS
        self.last_event_B = None

        # ========= 共享状态 =========
        self.logs = ["你发现了时间的裂隙……"]
        self.day = 1
        self.depth = 1
        self.exit_pos = [config.GRID_SIZE - 1, config.GRID_SIZE - 1]
        self.enemies = []
        self.weapons = []
        self.ground_items = []    # 地面回响碎片 (dict 格式)
        self.team_echoes = []     # 团队共享回响记忆
        self.current_message = None  # 当前拾取的回响文本
        self.message_timer = 0       # 显示计时器（帧）
        self.generate_level()

    # ── 工具：获取/设置某 agent 的属性 ──
    _ATTR_MAP = {
        "A": {"pos": "player_pos", "hp": "player_hp",
              "weapon_bonus": "weapon_bonus", "collected_echoes": "collected_echoes",
              "left_steps": "left_steps", "last_event": "last_event"},
        "B": {"pos": "player_B_pos", "hp": "player_B_hp",
              "weapon_bonus": "player_B_weapon_bonus", "collected_echoes": "player_B_collected_echoes",
              "left_steps": "player_B_left_steps", "last_event": "last_event_B"},
    }

    def _agent_attr(self, agent_id, attr):
        return getattr(self, self._ATTR_MAP[agent_id][attr])

    def _set_agent_attr(self, agent_id, attr, value):
        setattr(self, self._ATTR_MAP[agent_id][attr], value)

    # ── 地图生成 ──
    def get_random_empty_position(self, occupied):
        while True:
            x = random.randint(0, config.GRID_SIZE - 1)
            y = random.randint(0, config.GRID_SIZE - 1)
            pos = (x, y)
            if pos not in occupied:
                occupied.add(pos)
                return [x, y]

    def generate_level(self):
        self.enemies = []
        self.weapons = []
        self.ground_items = []

        occupied = set()
        occupied.add(tuple(self.player_pos))
        occupied.add(tuple(self.player_B_pos))
        occupied.add(tuple(self.exit_pos))

        self.generate_enemies(occupied)
        self.generate_weapons(occupied)
        self.generate_civ_echoes(occupied)

    def generate_civ_echoes(self, occupied):
        """每层放置 2-3 个文明级回响碎片"""
        civ = get_civilization(self.depth)
        texts = ECHO_FRAGMENTS[civ]["civilization"]
        count = random.randint(2, 3)
        for _ in range(count):
            pos = self.get_random_empty_position(occupied)
            self.ground_items.append({
                "pos": pos,
                "memory": random.choice(texts),
                "tier": "civilization",
                "civ": civ,
            })

    def generate_enemies(self, occupied):
        enemy_num = random.randint(1, 3)
        for _ in range(enemy_num):
            enemy_pos = self.get_random_empty_position(occupied)
            enemy = {
                "pos": enemy_pos,
                "hp": config.ENEMY_HP,
                "damage": config.ENEMY_DAMAGE,
            }
            self.enemies.append(enemy)

    def generate_weapons(self, occupied):
        weapon_num = random.randint(0, 2)
        for _ in range(weapon_num):
            weapon_pos = self.get_random_empty_position(occupied)
            weapon = {"pos": weapon_pos, "bonus": config.WEAPON_BONUS}
            self.weapons.append(weapon)

    # ── 单玩家接口 (env.py / 旧训练兼容) ──
    def move_player(self, dx, dy):
        return self.move_agent("A", dx, dy)

    # ── 双玩家核心 ──
    def move_agent(self, agent_id, dx, dy):
        """agent_id = 'A' 或 'B'"""
        pos = self._agent_attr(agent_id, "pos")
        weapon_bonus = self._agent_attr(agent_id, "weapon_bonus")

        # 清空事件
        self._set_agent_attr(agent_id, "last_event", None)

        # 步数统一扣减
        steps = self._agent_attr(agent_id, "left_steps")
        self._set_agent_attr(agent_id, "left_steps", steps - 1)

        target_x = pos[0] + dx
        target_y = pos[1] + dy

        if not (0 <= target_x < config.GRID_SIZE and 0 <= target_y < config.GRID_SIZE):
            # 撞墙：无事发生
            return

        # ── 战斗判定 ──
        attacked_enemy = None
        for enemy in self.enemies:
            if enemy["pos"] == [target_x, target_y]:
                attacked_enemy = enemy
                break

        if attacked_enemy:
            player_damage = 10 + weapon_bonus
            attacked_enemy["hp"] -= player_damage
            self.add_log(
                f"[{agent_id}] ⚔️ 攻击了怪物！造成 {player_damage} 点伤害，"
                f"怪物剩余血量: {attacked_enemy['hp']}"
            )
            self._set_agent_attr(agent_id, "last_event", "hit_enemy")

            if attacked_enemy["hp"] <= 0:
                self.add_log(f"[{agent_id}] 💀 记忆在消融，怪物化作了碎片...")
                on_monster_death(self, attacked_enemy)
                self.add_log(f"[{agent_id}] ✨一段回响留在了原地")
                self.enemies.remove(attacked_enemy)
                self._set_agent_attr(agent_id, "last_event", "kill_enemy")
        else:
            # ── 移动到目标位置 ──
            # 检查目标格是否被对方玩家占据
            other = "B" if agent_id == "A" else "A"
            other_pos = self._agent_attr(other, "pos")
            if target_x == other_pos[0] and target_y == other_pos[1]:
                # 目标格被对方占据，不能移动
                return

            pos[0] = target_x
            pos[1] = target_y
            self._check_intersections(agent_id)

        # ── 如果任一玩家死后事件为 death → 不触发怪物回合 ──
        event_a = self._agent_attr("A", "last_event")
        event_b = self._agent_attr("B", "last_event")
        if event_a != "death" and event_b != "death":
            self.enemies_turn()

    def _check_intersections(self, agent_id):
        pos = self._agent_attr(agent_id, "pos")

        # 武器
        for weapon in self.weapons:
            if pos == weapon["pos"]:
                current = self._agent_attr(agent_id, "weapon_bonus")
                self._set_agent_attr(agent_id, "weapon_bonus", current + weapon["bonus"])
                self.weapons.remove(weapon)
                self._set_agent_attr(agent_id, "last_event", "get_weapon")
                self.add_log(f"[{agent_id}] 捡到了武器！+{weapon['bonus']} 攻击力")
                break

        # 回声 (ground_items)
        picked = on_player_step(self, pos)
        if picked:
            self._set_agent_attr(agent_id, "last_event", "pickup_echo")
            self.add_log(f"[{agent_id}] 📖回响 {picked['memory']}")
            # 同时计入 agent 个人统计（兼容侧边栏旧字段）
            collected = self._agent_attr(agent_id, "collected_echoes")
            collected.append(picked)

        # 出口 —— 只有真人玩家 A 能触发下潜
        if pos == self.exit_pos and agent_id == "A":
            self.add_log(f"[A] 找到了出口，进入下一层……")
            self.day += 1
            self.depth += 1
            self._set_agent_attr(agent_id, "last_event", "descend")

            # 重置双方位置和步数
            self.player_pos = [0, 0]
            self.player_B_pos = [0, config.GRID_SIZE - 1]
            self.left_steps = config.MAX_STEPS
            self.player_B_left_steps = config.MAX_STEPS

            self.generate_level()

    def enemies_turn(self):
        """怪物回合：追猎概率随深度递增。追最近玩家。"""
        directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]

        if self.depth <= 7:
            chase_prob = 0.0
        elif self.depth <= 15:
            chase_prob = 0.25
        else:
            chase_prob = 0.40

        for enemy in self.enemies:
            # 选择追猎目标：A 或 B 中较近的
            dist_a = abs(enemy["pos"][0] - self.player_pos[0]) + abs(enemy["pos"][1] - self.player_pos[1])
            dist_b = abs(enemy["pos"][0] - self.player_B_pos[0]) + abs(enemy["pos"][1] - self.player_B_pos[1])
            target_player = "A" if dist_a <= dist_b else "B"
            target_pos = self.player_pos if target_player == "A" else self.player_B_pos

            if random.random() < chase_prob:
                diff_x = target_pos[0] - enemy["pos"][0]
                diff_y = target_pos[1] - enemy["pos"][1]
                if abs(diff_x) > abs(diff_y):
                    dx = 1 if diff_x > 0 else -1
                    dy = 0
                elif abs(diff_y) > abs(diff_x):
                    dx = 0
                    dy = 1 if diff_y > 0 else -1
                else:
                    dx, dy = random.choice(directions)
            else:
                dx, dy = random.choice(directions)

            target_x = enemy["pos"][0] + dx
            target_y = enemy["pos"][1] + dy

            if 0 <= target_x < config.GRID_SIZE and 0 <= target_y < config.GRID_SIZE:
                # 检查是否击中玩家 A
                if [target_x, target_y] == self.player_pos:
                    self.player_hp -= enemy["damage"]
                    self.add_log(f"🩸 怪物袭击了你！-{enemy['damage']} HP，剩余: {self.player_hp}")
                    if self.player_hp <= 0:
                        self.last_event = "death"
                        self.add_log("⬛ 你的意识消散在了裂隙中...")
                # 检查是否击中玩家 B
                elif [target_x, target_y] == self.player_B_pos:
                    self.player_B_hp -= enemy["damage"]
                    self.add_log(f"🩸 怪物袭击了B！-{enemy['damage']} HP，剩余: {self.player_B_hp}")
                    if self.player_B_hp <= 0:
                        self.last_event_B = "death"
                        self.add_log("⬛ B 的意识消散在了裂隙中...")
                else:
                    enemy["pos"] = [target_x, target_y]

    def add_log(self, message):
        self.logs.append(message)
        if len(self.logs) > 3:
            self.logs.pop(0)

    def build_obs_for_agent(self, agent_id):
        """构建 agent 视角的观测矩阵 (10, 16, 16)"""
        import numpy as np

        obs = np.zeros((10, config.GRID_SIZE, config.GRID_SIZE), dtype=np.float32)
        other = "B" if agent_id == "A" else "A"

        px, py = self._agent_attr(agent_id, "pos")
        ox, oy = self._agent_attr(other, "pos")
        ex, ey = self.exit_pos

        obs[0, py, px] = 1.0
        obs[1, ey, ex] = 1.0
        for enemy in self.enemies:
            x, y = enemy["pos"]
            obs[2, y, x] = enemy["hp"] / config.ENEMY_HP
        for weapon in self.weapons:
            x, y = weapon["pos"]
            obs[3, y, x] = 1.0
        for item in self.ground_items:
            x, y = item["pos"]
            obs[4, y, x] = 1.0
        obs[5, :, :] = self._agent_attr(agent_id, "hp") / config.PLAYER_HP
        obs[6, :, :] = (10 + self._agent_attr(agent_id, "weapon_bonus")) / 30.0
        obs[7, :, :] = self._agent_attr(agent_id, "left_steps") / config.MAX_STEPS
        obs[8, :, :] = self.depth / 20.0
        obs[9, oy, ox] = 1.0

        return obs


# =====================================================
# 模块级工具：怪物死亡 → 回响生成 / 玩家踩格 → 拾取
# =====================================================

def on_monster_death(state, monster):
    """怪物死亡时 75% 概率掉落个体回响碎片"""
    if random.random() > 0.75:
        return None
    civ = get_civilization(state.depth)
    if not ECHO_FRAGMENTS[civ]["individual"]:
        return None
    memory = random.choice(ECHO_FRAGMENTS[civ]["individual"])
    echo = {
        "pos": monster["pos"].copy(),
        "memory": memory,
        "tier": "individual",
        "civ": civ,
    }
    state.ground_items.append(echo)
    return echo


def on_player_step(state, pos):
    """检测玩家是否踩到回响，拾取并显示消息"""
    for item in state.ground_items:
        if item["pos"] == pos:
            state.team_echoes.append(item)
            state.current_message = item["memory"]
            state.message_timer = 45
            state.ground_items.remove(item)
            return item
    return None


def get_ending_text(state):
    """根据团队收集回响数量返回结局文案"""
    count = len(state.team_echoes)
    if count == 0:
        return "他们走得很深，但没有带走任何东西。"
    elif count <= 3:
        return "他们记住了几句话。也许不多，但足够让下一个人知道，这里曾经有人停留过。"
    else:
        return (
            f"第五次尝试。他们收集了 {count} 段回响，然后继续往下走了。\n"
            f"没有人替他们下判断。"
        )
