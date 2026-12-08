import os
import random
import sys
import time
import math  # 角度の計算に使用する
import pygame as pg


WIDTH = 1100  # ゲームウィンドウの幅
HEIGHT = 650  # ゲームウィンドウの高さ
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    オブジェクトが画面内or画面外を判定し，真理値タプルを返す関数
    引数：こうかとんや爆弾，ビームなどのRect
    戻り値：横方向，縦方向のはみ出し判定結果（画面内：True／画面外：False）
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False
    return yoko, tate


class Bird:
    """
    ゲームキャラクター（こうかとん）に関するクラス
    """
    delta = {  # 押下キーと移動量の辞書
        pg.K_UP: (0, -5),
        pg.K_DOWN: (0, +5),
        pg.K_LEFT: (-5, 0),
        pg.K_RIGHT: (+5, 0),
    }
    img0 = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    img = pg.transform.flip(img0, True, False)  # デフォルトのこうかとん（右向き）
    imgs = {  # 0度から反時計回りに定義
        (+5, 0): img,  # 右
        (+5, -5): pg.transform.rotozoom(img, 45, 0.9),  # 右上
        (0, -5): pg.transform.rotozoom(img, 90, 0.9),  # 上
        (-5, -5): pg.transform.rotozoom(img0, -45, 0.9),  # 左上
        (-5, 0): img0,  # 左
        (-5, +5): pg.transform.rotozoom(img0, 45, 0.9),  # 左下
        (0, +5): pg.transform.rotozoom(img, -90, 0.9),  # 下
        (+5, +5): pg.transform.rotozoom(img, -45, 0.9),  # 右下
    }

    def __init__(self, xy: tuple[int, int]):
        """
        こうかとん画像Surfaceを生成する
        引数 xy：こうかとん画像の初期位置座標タプル
        """
        self.img = __class__.imgs[(+5, 0)]
        self.dire =(+5,0)
        self.rct: pg.Rect = self.img.get_rect()
        self.rct.center = xy

    def change_img(self, num: int, screen: pg.Surface):
        """
        こうかとん画像を切り替え，画面に転送する
        引数1 num：こうかとん画像ファイル名の番号
        引数2 screen：画面Surface
        """
        self.img = pg.transform.rotozoom(pg.image.load(f"fig/{num}.png"), 0, 0.9)
        screen.blit(self.img, self.rct)

    def update(self, key_lst: list[bool], screen: pg.Surface):
        """
        押下キーに応じてこうかとんを移動させる
        引数1 key_lst：押下キーの真理値リスト
        引数2 screen：画面Surface
        """
        sum_mv = [0, 0]

        for k, mv in __class__.delta.items():
            if key_lst[k]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]
        self.rct.move_ip(sum_mv)
        if check_bound(self.rct) != (True, True):
            self.rct.move_ip(-sum_mv[0], -sum_mv[1])
        # if not (sum_mv[0] == 0 and sum_mv[1] == 0):
        #     self.img = __class__.imgs[tuple(sum_mv)]
        # #練習問題４：Beamクラスを改良

        if not (sum_mv[0] == 0 and sum_mv[1] == 0):
            self.dire = tuple(sum_mv)
            self.img = __class__.imgs[self.dire]

        # こうかとんを画面に表示する
        screen.blit(self.img, self.rct)

#練習問題１
#練習問題４：.向きに応じたビーム：directionブランチ

class Beam:
    """
    こうかとんの向きにビームを発射するクラス。
    巨大化スキルが有効な場合、ビームを5倍に拡大する。
    """
    def __init__(self, bird: "Bird", giant=False):
        # ビーム画像を読み込む
        img = pg.image.load("fig/beam.png")

        # こうかとんの向きを取得する
        self.vx, self.vy = bird.dire
        # 直交座標からラジアン単位の角度を計算する
        rad = math.atan2(-self.vy, self.vx)

        # ラジアンを度数に変換する
        angle = math.degrees(rad)


#演習問題５： 巨大化スキルが有効なら5倍に拡大する
        scale = 5 if giant else 1       
        self.img = pg.transform.rotozoom(img, angle, scale)

        # # 進行方向に合わせてビーム画像を回転させる
        # self.img = pg.transform.rotozoom(img, angle, 1)


        # ビームの表示位置を設定する
        self.rct = self.img.get_rect()
         # こうかとんの中心座標と進行方向からビームの初期位置を設定する
        self.rct.centerx = int(
            bird.rct.centerx + bird.rct.width * self.vx / 5
        )
        self.rct.centery = int(
            bird.rct.centery + bird.rct.height * self.vy / 5
        )

    def update(self, screen):
        """
        ビームを速度ベクトルvx、vyに基づいて移動させ、画面に描画する。

        引数 screen：ゲーム画面Surface
        """
        # 画面内にある場合、ビームを移動して表示する
        if check_bound(self.rct) == (True, True):
            self.rct.move_ip(self.vx, self.vy)
            screen.blit(self.img, self.rct)

    # """
    # こうかとんが放つビームに関するクラス
    # """
    # def __init__(self, bird:"Bird"):
    #     """
    #     ビーム画像Surfaceを生成する
    #     引数 bird：ビームを放つこうかとん（Birdインスタンス）
    #     """
    #     self.img = pg.image.load(f"fig/beam.png")
    #     self.rct = self.img.get_rect()
    #     self.rct.centery = bird.rct.centery
    #     self.rct.left = bird.rct.right
    #     self.vx, self.vy = +5, 0
    #     self.vx, self.vy = -5, 0
    #     self.vx, self.vy = 0,+5
    #     self.vx, self.vy =  0,-5

    # def update(self, screen: pg.Surface):
    #     """
    #     ビームを速度ベクトルself.vx, self.vyに基づき移動させる
    #     引数 screen：画面Surface
    #     """
    #     if check_bound(self.rct) == (True, True):
    #         self.rct.move_ip(self.vx, self.vy)
    #         screen.blit(self.img, self.rct)    
#演習問題１
class Score:
    """
   スコアを管理して画面に表示するクラス。

    __init__メソッドでは、pg.font.Font()を使って
    文字のフォントとサイズを設定する。
    また、文字の色、スコアの初期値を設定し、
    render()を使って最初のスコア表示用Surfaceを作成する。
    get_rect()で文字列の表示範囲を取得し、
    centerを使って画面上の表示位置を設定する。

    update()メソッドでは、render()を使って
    現在のスコアを文字列としてSurfaceに変換する。
    その後、screen.blit()を使って
    スコアをゲーム画面に描画する。

    ゲーム中にscoreの値が変更されると、
    update()が呼び出されたときに最新のスコアが表示される。
    """
    def __init__(self):
        # フォントの設定
        self.fonto = pg.font.Font(None, 50)

        # 文字色の設定（青）
        self.color = (0, 0, 255)

        # スコアの初期値
        self.score = 0

        # 文字列Surfaceの生成
        self.img = self.fonto.render("Score: 0", 0, self.color)

        # 文字列の中心座標
        self.rct = self.img.get_rect()
        self.rct.center = (100, HEIGHT - 50)

    def update(self, screen: pg.Surface):
        """
        スコアを画面に表示する
        """
        self.img = self.fonto.render(f"Score: {self.score}", 0, self.color)
        screen.blit(self.img, self.rct)
class Explosion:
    """
    爆弾がビームに当たったときに発生する爆発エフェクトを管理するクラス。

    __init__メソッドでは、pg.image.load()を使って
    explosion.gifの画像を読み込む。
    pg.transform.flip()を使って元の画像を上下左右に反転させた画像も作成し、
    2つの画像Surfaceをリストに格納する。

    get_rect()で爆発画像の表示範囲を取得し、
    爆発した爆弾のrct.centerを使って表示位置を設定する。
    また、lifeに爆発エフェクトの表示時間を設定する。

    update()メソッドでは、lifeの値を1ずつ減らす。
    lifeが0より大きい場合、lifeの値に応じて
    2つの画像Surfaceを交互に切り替え、
    screen.blit()を使って画面に爆発を描画する。
    """
    def __init__(self, bomb: "Bomb"):
        """
        爆発エフェクトの画像と表示位置、表示時間を設定する。

        引数 bomb：爆発した爆弾（Bombインスタンス）
        """
        # explosion.gifの画像を読み込む
        self.img = pg.image.load("fig/explosion.gif")

        # 元の画像と上下左右に反転した画像をリストに格納する
        self.imgs = [self.img, pg.transform.flip(self.img, True, True)]

        # 爆発画像の表示範囲を取得する
        self.rct = self.img.get_rect()

        # 爆発した爆弾の中心座標に表示位置を設定する
        self.rct.center = bomb.rct.center

        # 爆発エフェクトの表示時間を設定する
        self.life = 20

    def update(self, screen: pg.Surface):
        """
        爆発エフェクトの表示時間を減らし、画像を交互に切り替えて描画する。

        引数 screen：ゲーム画面Surface
        """
        # 爆発の経過時間を1減らす
        self.life -= 1

        # 表示時間が残っている場合、爆発エフェクトを描画する
        if self.life > 0:
            # lifeの値に応じて2つの画像を交互に切り替える
            self.img = self.imgs[self.life % 2]

            # 爆発画像を画面に描画する
            screen.blit(self.img, self.rct)
class Bomb:
    """
    爆弾に関するクラス
    """
    def __init__(self, color: tuple[int, int, int], rad: int):
        """
        引数に基づき爆弾円Surfaceを生成する
        引数1 color：爆弾円の色タプル
        引数2 rad：爆弾円の半径
        """
        self.img = pg.Surface((2*rad, 2*rad))
        pg.draw.circle(self.img, color, (rad, rad), rad)
        self.img.set_colorkey((0, 0, 0))
        self.rct = self.img.get_rect()
        self.rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
        self.vx, self.vy = +5, +5

    def update(self, screen: pg.Surface):
        """
        爆弾を速度ベクトルself.vx, self.vyに基づき移動させる
        引数 screen：画面Surface
        """
        yoko, tate = check_bound(self.rct)
        if not yoko:
            self.vx *= -1
        if not tate:
            self.vy *= -1
        self.rct.move_ip(self.vx, self.vy)
        screen.blit(self.img, self.rct)

def main():
    pg.display.set_caption("たたかえ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")

    bird = Bird((300, 200))
    score = Score()  # スコアの初期化

    #bomb bonus still 
    NUM_OF_BOMBS = 5
    bombs = [Bomb((255, 0, 0), 10) for _ in range(NUM_OF_BOMBS)]
    beams = []       # ビームを管理するリスト
    explosions = []  # 爆発エフェクトを管理するリスト
    # 巨大化スキルの終了時刻
    # 巨大化スキルの設定
    GIANT_DURATION = 3       # スキルの有効時間
    GIANT_COOLDOWN = 10      # スキルの再使用待ち時間
    giant_end_time = 0        # スキルの終了時刻
    giant_cooldown_end = 0    # スキルの再使用可能時刻

    # ビームの発射設定
    BEAM_COOLDOWN = 0.5      # 次のビームを発射するまでの時間
    beam_cooldown_end = 0    # 次のビームを発射できる時刻

    # 画面表示用フォント
    skill_font = pg.font.Font(None, 32)
    clock = pg.time.Clock()
    tmr = 0

    while True:
        # for event in pg.event.get():
        #     if event.type == pg.QUIT:
        #         return

        #     # if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:
        #     #     beam = Beam(bird)
        #     if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:
        #     #    beams.append(Beam(bird))
        #     # 巨大化スキルが有効か確認する
        #         giant = time.time() < giant_end_time

        #         # スキルの状態に応じてビームを発射する
        #         beams.append(Beam(bird, giant))

        for event in pg.event.get():
            if event.type == pg.QUIT:
                return

            now = time.time()

            # Eキーで巨大化スキルを発動する
            if event.type == pg.KEYDOWN and event.key == pg.K_e:
                if now >= giant_cooldown_end:
                    giant_end_time = now + GIANT_DURATION
                    giant_cooldown_end = now + GIANT_DURATION + GIANT_COOLDOWN

            # SPACEキーでビームを発射する
            if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:
                if now >= beam_cooldown_end:
                    # 巨大化スキルが有効か確認する
                    giant = now < giant_end_time

                    # ビームを1発発射する
                    beams.append(Beam(bird, giant))

                    # 次の発射可能時刻を設定する
                    beam_cooldown_end = now + BEAM_COOLDOWN


        screen.blit(bg_img, [0, 0])

        # こうかとんと爆弾の衝突判定
        for bomb in bombs:

            if bird.rct.colliderect(bomb.rct):
                bird.change_img(8, screen)
                fonto = pg.font.Font(None,80)
                txt = fonto.render ("Game Over ", True,(255,0,0))
                screen.blit(txt, [WIDTH//2-150, HEIGHT//2-150])
                pg.display.update()
                time.sleep(1)
                return


        # # ビームと爆弾の衝突判定
        # if beam is not None:
        #     for bomb in bombs:
        #         if beam.rct.colliderect(bomb.rct):
        #             bombs[bombs.index(bomb)] = None
        #             beam = None
        #             score.score += 1  # スコアを1点増やす
        #             break

        # 演習問題２・３：ビームと爆弾の衝突判定
        for i, beam in enumerate(beams):
            if beam is None:
                continue

            for j, bomb in enumerate(bombs):
                if bomb is None:
                    continue

                # ビームと爆弾が衝突した場合
                if beam.rct.colliderect(bomb.rct):

                    # 爆発エフェクトのインスタンスを生成してリストに追加する
                    explosions.append(Explosion(bomb))

                    # 衝突した爆弾とビームをNoneにする
                    bombs[j] = None
                    beams[i] = None

                    # スコアを1点加算する
                    score.score += 1

                    break

        # Noneになったビームと爆弾をリストから削除する
        beams = [beam for beam in beams if beam is not None]
        bombs = [bomb for bomb in bombs if bomb is not None]

#演習問題５

            
        # キーボードの入力状態を取得する
        key_lst = pg.key.get_pressed()

        # # 現在の時刻を取得する
        # now = time.time()

        # # SPACEキーを押すと巨大化スキルを発動する
        # if key_lst[pg.K_SPACE] and now > giant_end_time:
        #     giant_end_time = now + 3

        # こうかとんを移動させる
        bird.update(key_lst, screen)

        bird.update(key_lst, screen)

        for beam in beams:
            beam.update(screen)

        beams = [beam for beam in beams
                if check_bound(beam.rct) == (True, True)]
        # if beam is not None :
        #  beam.update(screen)   
        # 爆弾を移動させて画面に表示する
        for bomb in bombs:
            bomb.update(screen)

        # 爆発エフェクトを更新して画面に表示する
        for explosion in explosions:
            explosion.update(screen)

        # lifeが0より大きい爆発エフェクトだけを残す
        explosions = [explosion for explosion in explosions
                    if explosion.life > 0]

        # スコアを画面に表示する
        score.update(screen)


#演習問題５
        # 現在時刻を取得する
        now = time.time()

        # 巨大化スキルの残り時間を計算する
        giant_remaining = max(0, giant_end_time - now)

        # スキルの状態を表示する
        if giant_remaining > 0:
            skill_text = f"Giant Beam: ACTIVE {giant_remaining:.1f}s"
        elif now < giant_cooldown_end:
            skill_text = f"Giant Beam: COOL {giant_cooldown_end - now:.1f}s"
        else:
            skill_text = "Giant Beam: READY"

        # ビームの発射クールタイムを表示する
        if now < beam_cooldown_end:
            beam_text = f"Beam: COOL {beam_cooldown_end - now:.1f}s"
        else:
            beam_text = "Beam: READY"

        # 画面に文字を表示する
        skill_img = skill_font.render(skill_text, True, (255, 255, 0))
        beam_img = skill_font.render(beam_text, True, (255, 255, 255))

        screen.blit(skill_img, (20, 20))
        screen.blit(beam_img, (20, 55))


        # 画面を更新する
        pg.display.update()    
        tmr += 1
        clock.tick(50)

if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()