"""데모/검사용 방향·점프 입력. 좌표 이동 없이 실제 Player 물리를 사용한다."""
def controls(player,target):
    x,y = target
    dx = x-player.x
    direction = 1 if dx > 5 else -1 if dx < -5 else 0
    jump = player.grounded and y > player.y+5
    if not player.grounded and player.jumps_used < 2 and player.vy < 30:
        jump = y > player.y-25 and (abs(dx)>5 or player.y < y+5)
    return direction,jump


def arrived(player,target):
    return abs(player.x-target[0]) <= 8 and abs(player.y-target[1]) < 1 and player.grounded


def walk_route(room,scale=1,fps=60):
    from player import Player
    p = Player(*room.route[0])
    world = room.create_world()
    if scale > 1:
        p.abilities.giant_remaining = 1000
        p.refresh_stats()
    for target in room.route[1:]:
        for _ in range(fps*8):
            d,j = controls(p,target)
            p.update(1/fps,d,j,world)
            if arrived(p,target):
                break
        else:
            raise AssertionError((room.name,target,p.x,p.y,p.vy,scale,fps))
    return p
