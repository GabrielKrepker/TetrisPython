#!/usr/bin/env python3

# File: tetris.py 
# Description: Main file with tetris game.
# Author: Pavel Benáček <pavel.benacek@gmail.com>

# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
# 
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
# 
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

import pygame
import random
import math
import block
import constants

class Tetris(object):

    def __init__(self,bx,by):
        self.resx = bx*constants.BWIDTH+2*constants.BOARD_HEIGHT+constants.BOARD_MARGIN
        self.resy = by*constants.BHEIGHT+2*constants.BOARD_HEIGHT+constants.BOARD_MARGIN

        self.board_up    = pygame.Rect(0,constants.BOARD_UP_MARGIN,self.resx,constants.BOARD_HEIGHT)
        self.board_down  = pygame.Rect(0,self.resy-constants.BOARD_HEIGHT,self.resx,constants.BOARD_HEIGHT)
        self.board_left  = pygame.Rect(0,constants.BOARD_UP_MARGIN,constants.BOARD_HEIGHT,self.resy)
        self.board_right = pygame.Rect(self.resx-constants.BOARD_HEIGHT,constants.BOARD_UP_MARGIN,constants.BOARD_HEIGHT,self.resy)

        self.blk_list    = []

        self.start_x = math.ceil(self.resx/2.0)
        self.start_y = constants.BOARD_UP_MARGIN + constants.BOARD_HEIGHT + constants.BOARD_MARGIN

        self.block_data = (
            ([[0,0],[1,0],[2,0],[3,0]],constants.RED,True),
            ([[0,0],[1,0],[0,1],[-1,1]],constants.GREEN,True),
            ([[0,0],[1,0],[2,0],[2,1]],constants.BLUE,True),
            ([[0,0],[0,1],[1,0],[1,1]],constants.ORANGE,False),
            ([[-1,0],[0,0],[0,1],[1,1]],constants.GOLD,True),
            ([[0,0],[1,0],[2,0],[1,1]],constants.PURPLE,True),
            ([[0,0],[1,0],[2,0],[0,1]],constants.CYAN,True),
        )

        self.blocks_in_line = bx if bx%2 == 0 else bx-1
        self.blocks_in_pile = by

        self.score = 0
        self.speed = 1
        self.score_level = constants.SCORE_LEVEL

        # HOLD
        self.hold_block_data = None
        self.current_block_data = None
        self.can_hold = True

    def apply_action(self):
        for ev in pygame.event.get():

            if ev.type == pygame.QUIT or (ev.type == pygame.KEYDOWN and ev.unicode == 'q'):
                self.done = True

            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_DOWN:
                    self.active_block.move(0,constants.BHEIGHT)
                if ev.key == pygame.K_LEFT:
                    self.active_block.move(-constants.BWIDTH,0)
                if ev.key == pygame.K_RIGHT:
                    self.active_block.move(constants.BWIDTH,0)
                if ev.key == pygame.K_SPACE:
                    self.active_block.rotate()
                if ev.key == pygame.K_UP:
                    self.hard_drop()
                if ev.key == pygame.K_LSHIFT:
                    self.hold_piece()

            if ev.type == constants.TIMER_MOVE_EVENT:
                self.active_block.move(0,constants.BHEIGHT)

    def hold_piece(self):
        if not self.can_hold:
            return

        if self.active_block in self.blk_list:
            self.blk_list.remove(self.active_block)

        if self.hold_block_data is None:
            self.hold_block_data = self.current_block_data
            self.current_block_data = None
            self.new_block = True
        else:
            temp = self.hold_block_data
            self.hold_block_data = self.current_block_data
            self.current_block_data = temp

            self.active_block = block.Block(
                self.current_block_data[0],
                self.start_x,
                self.start_y,
                self.screen,
                self.current_block_data[1],
                self.current_block_data[2]
            )
            self.blk_list.append(self.active_block)

        self.can_hold = False

    def set_move_timer(self):
        speed = max(1,math.floor(constants.MOVE_TICK / self.speed))
        pygame.time.set_timer(constants.TIMER_MOVE_EVENT,speed)

    def run(self):
        pygame.init()
        pygame.font.init()

        self.myfont = pygame.font.SysFont(pygame.font.get_default_font(),constants.FONT_SIZE)
        self.screen = pygame.display.set_mode((self.resx,self.resy))
        pygame.display.set_caption("Tetris")

        self.set_move_timer()

        self.done = False
        self.game_over = False
        self.new_block = True

        while not(self.done) and not(self.game_over):
            self.get_block()
            self.game_logic()
            self.draw_game()

    def block_colides(self):
        for blk in self.blk_list:
            if blk == self.active_block:
                continue
            if(blk.check_collision(self.active_block.shape)):
                return True
        return False

    def game_logic(self):
        self.active_block.backup()
        self.apply_action()

        down_board = self.active_block.check_collision([self.board_down])
        any_border = self.active_block.check_collision([self.board_left, self.board_up, self.board_right])
        block_any = self.block_colides()

        if down_board or any_border or block_any:
            self.active_block.restore()

        # Testa se pode descer
        self.active_block.backup()
        self.active_block.move(0, constants.BHEIGHT)
        can_move_down = not self.block_colides() and not self.active_block.check_collision([self.board_down])
        self.active_block.restore()

        # Se não pode descer → trava peça e cria nova
        if down_board or not can_move_down:
            self.new_block = True
            self.current_block_data = None  # 🔥 ESSENCIAL

    def get_block(self):
        if self.new_block:

            if self.current_block_data:
                data = self.current_block_data
                self.current_block_data = None  # 🔥 IMPORTANTE
            else:
                data = random.choice(self.block_data)

            self.active_block = block.Block(
                data[0],
                self.start_x,
                self.start_y,
                self.screen,
                data[1],
                data[2]
            )

            self.blk_list.append(self.active_block)

            self.new_block = False
            self.can_hold = True

    def draw_hold_block(self):
        if self.hold_block_data:
            shape, color, _ = self.hold_block_data
            x_offset = 20
            y_offset = 50

            for sh in shape:
                rect = pygame.Rect(
                    x_offset + sh[0]*constants.BWIDTH,
                    y_offset + sh[1]*constants.BHEIGHT,
                    constants.BWIDTH,
                    constants.BHEIGHT
                )
                pygame.draw.rect(self.screen, color, rect)

    def draw_game(self):
        self.screen.fill(constants.BLACK)

        pygame.draw.rect(self.screen,constants.WHITE,self.board_up)
        pygame.draw.rect(self.screen,constants.WHITE,self.board_down)
        pygame.draw.rect(self.screen,constants.WHITE,self.board_left)
        pygame.draw.rect(self.screen,constants.WHITE,self.board_right)

        self.draw_hold_block()

        for blk in self.blk_list:
            blk.draw()

        pygame.display.flip()

    def hard_drop(self):
        """
        Move o bloco atual diretamente até o chão ou até colidir.
        """
        while True:
            # Testa movimento para baixo
            self.active_block.move(0, constants.BHEIGHT)

            # Se colidir, volta uma posição e para
            if self.block_colides() or self.active_block.check_collision([self.board_down]):
                self.active_block.move(0, -constants.BHEIGHT)
                break

        # Após cair, força geração de novo bloco
        self.new_block = True


if __name__ == "__main__":
    Tetris(16,30).run()