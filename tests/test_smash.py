from smash import (
    CHARACTERS,
    calculate_damage,
    charge_round_resource,
    create_fighter,
    fighter_sprite,
    gain_resource,
    health_bar,
    resource_value,
    spend_resource,
)


def test_every_fighter_has_required_stats_and_moves():
    required_moves = {"neutral", "side", "up", "down", "final"}

    assert CHARACTERS

    for data in CHARACTERS.values():
        assert data["hp"] > 0
        assert data["speed"] > 0
        assert required_moves.issubset(data["moves"])
        assert data["description"]


def test_create_fighter_starts_correctly():
    fighter = create_fighter("Cloud")

    assert fighter == {
        "name": "Cloud",
        "hp": 100,
        "speed": 0.90,
        "stocks": 3,
        "final_meter": 0,
        "limit": 0,
        "ko_meter": 0,
        "resources": {"limit": 0},
        "used_final": False,
    }


def test_health_bar_is_full_at_max_hp():
    fighter = create_fighter("Mario")

    assert health_bar(fighter) == "[####################]"


def test_fighter_sprite_exists_for_every_character():
    for name in CHARACTERS:
        sprite = fighter_sprite(name)
        assert isinstance(sprite, list)
        assert len(sprite) == 4


def test_damage_uses_base_damage_when_random_bonus_is_zero(monkeypatch):
    monkeypatch.setattr("smash.random.randint", lambda a, b: 0)

    fighter = create_fighter("Mario")
    move_name, damage, critical = calculate_damage(fighter, "neutral")

    assert move_name == "Fireball"
    assert damage == 8
    assert critical is False


def test_cloud_limit_break_adds_damage_and_resets_limit(monkeypatch):
    monkeypatch.setattr("smash.random.randint", lambda a, b: 0)

    fighter = create_fighter("Cloud")
    fighter["limit"] = 100

    move_name, damage, critical = calculate_damage(fighter, "down")

    assert move_name == "Limit Break"
    assert damage == 28
    assert fighter["limit"] == 0
    assert critical is False


def test_little_mac_ko_punch(monkeypatch):
    monkeypatch.setattr("smash.random.randint", lambda a, b: 0)

    fighter = create_fighter("Little Mac")
    fighter["ko_meter"] = 100

    move_name, damage, critical = calculate_damage(fighter, "neutral")

    assert move_name == "KO Punch"
    assert damage == 32
    assert fighter["ko_meter"] == 0
    assert critical is False


def test_ness_magnet_deals_no_damage(monkeypatch):
    monkeypatch.setattr("smash.random.randint", lambda a, b: 0)

    fighter = create_fighter("Ness")

    move_name, damage, critical = calculate_damage(fighter, "down")

    assert move_name == "Magnet"
    assert damage == 0
    assert critical is False


def test_terry_go_moves_are_available(monkeypatch):
    monkeypatch.setattr("smash.random.randint", lambda a, b: 0)

    fighter = create_fighter("Terry")

    geyser_name, geyser_damage, _ = calculate_damage(
        fighter, "power_geyser"
    )
    wolf_name, wolf_damage, _ = calculate_damage(
        fighter, "buster_wolf"
    )

    assert geyser_name == "Power Geyser"
    assert geyser_damage == 40
    assert wolf_name == "Buster Wolf"
    assert wolf_damage == 48


def test_fighter_helpers_clamp_damage_and_healing():
    fighter = create_fighter("Mario")

    assert fighter.is_alive is True
    assert fighter.take_damage(20) == 75
    assert fighter.heal(10) == 10
    assert fighter.heal(999) == 10
    assert fighter.take_damage(999) == 0
    assert fighter.is_alive is False


def test_resource_helpers_enforce_caps_and_spending():
    fighter = create_fighter("Mario")

    assert resource_value(fighter) == 0
    assert gain_resource(fighter, 2) == 2
    assert gain_resource(fighter, 99) == 1
    assert resource_value(fighter) == 3
    assert spend_resource(fighter, 2) is True
    assert resource_value(fighter) == 1
    assert spend_resource(fighter, 2) is False
    assert resource_value(fighter) == 1


def test_mario_fire_charge_empowers_fireball(monkeypatch):
    monkeypatch.setattr("smash.random.randint", lambda a, b: 0)
    fighter = create_fighter("Mario")
    gain_resource(fighter, 1)

    move_name, damage, _ = calculate_damage(fighter, "neutral")

    assert move_name == "Fireball"
    assert damage == 18
    assert resource_value(fighter) == 0


def test_sora_spends_magic_points_to_boost_special_move(monkeypatch):
    monkeypatch.setattr("smash.random.randint", lambda a, b: 0)
    fighter = create_fighter("Sora")

    move_name, damage, _ = calculate_damage(fighter, "side")

    assert move_name == "Sonic Blade"
    assert damage == 25
    assert resource_value(fighter) == 30


def test_round_resource_gain_and_kazuya_rage(monkeypatch):
    mario = create_fighter("Mario")
    charge_round_resource(mario)
    assert resource_value(mario) == 1

    kazuya = create_fighter("Kazuya")
    kazuya["hp"] = 50
    charge_round_resource(kazuya)
    assert resource_value(kazuya) == 20


def test_kazuya_rage_drive_spends_rage_and_boosts_damage(monkeypatch):
    monkeypatch.setattr("smash.random.randint", lambda a, b: 0)
    fighter = create_fighter("Kazuya")
    gain_resource(fighter, 50)

    move_name, damage, _ = calculate_damage(fighter, "down")

    assert move_name == "Hell's Door"
    assert damage == 48
    assert resource_value(fighter) == 0


def test_all_fighters_have_valid_resource_definitions():
    for name, data in CHARACTERS.items():
        config = data["resource"]
        fighter = create_fighter(name)
        assert config["key"]
        assert config["label"]
        assert config["max"] > 0
        assert 0 <= config["start"] <= config["max"]
        assert resource_value(fighter) == config["start"]


def test_resource_gains_never_exceed_configured_maximum():
    for name, data in CHARACTERS.items():
        fighter = create_fighter(name)
        gain_resource(fighter, data["resource"]["max"] * 2)
        assert resource_value(fighter) <= data["resource"]["max"]

def test_luigi_misfire_charge_empowers_green_missile(monkeypatch):
    monkeypatch.setattr("smash.random.randint", lambda a, b: 0)
    fighter = create_fighter("Luigi")
    gain_resource(fighter, 1)

    move_name, damage, _ = calculate_damage(fighter, "side")

    assert move_name == "Green Missile"
    assert damage == 37
    assert resource_value(fighter) == 0


def test_duck_hunt_attack_is_weaker_without_ammo(monkeypatch):
    monkeypatch.setattr("smash.random.randint", lambda a, b: 0)
    fighter = create_fighter("Duck Hunt Duo")
    fighter["resources"]["ammo"] = 0

    move_name, damage, _ = calculate_damage(fighter, "neutral")

    assert move_name == "Can"
    assert damage == 6
    assert resource_value(fighter) == 0


def test_kirby_copy_charge_empowers_neutral_attack(monkeypatch):
    monkeypatch.setattr("smash.random.randint", lambda a, b: 0)
    fighter = create_fighter("Kirby")
    gain_resource(fighter, 1)

    move_name, damage, _ = calculate_damage(fighter, "neutral")

    assert move_name == "Inhaler of Doom and Despair"
    assert damage == 11
    assert resource_value(fighter) == 0


def test_rob_fuel_empowers_thruster(monkeypatch):
    monkeypatch.setattr("smash.random.randint", lambda a, b: 0)
    fighter = create_fighter("R.O.B.")
    fighter["resources"]["fuel"] = 20

    move_name, damage, _ = calculate_damage(fighter, "up")

    assert move_name == "Thruster"
    assert damage == 13
    assert resource_value(fighter) == 0


def test_enemy_can_empower_move():
    from smash import enemy_can_empower_move

    mario = create_fighter("Mario")
    assert enemy_can_empower_move(mario, "neutral") is False

    gain_resource(mario, 1)
    assert enemy_can_empower_move(mario, "neutral") is True


def test_enemy_can_empower_move_checks_resource_cost():
    from smash import enemy_can_empower_move

    sora = create_fighter("Sora")

    assert enemy_can_empower_move(sora, "side") is True

    sora["resources"]["magic_points"] = 19
    assert enemy_can_empower_move(sora, "side") is False


def test_enemy_can_empower_move_rejects_unpowered_moves():
    from smash import enemy_can_empower_move

    kazuya = create_fighter("Kazuya")
    gain_resource(kazuya, 49)

    assert enemy_can_empower_move(kazuya, "down") is False

