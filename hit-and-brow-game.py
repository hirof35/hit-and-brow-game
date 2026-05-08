import tkinter as tk
from tkinter import messagebox, ttk
import random
import os
import itertools
import pygame

# 設定と定数
RANKING_FILE = "ranking.txt"

class HitAndBlowUltimate:
    def __init__(self, root):
        self.root = root
        self.root.title("Hit & Blow: Ultimate Edition")
        self.root.geometry("450x750")
        self.root.configure(bg="#2c3e50")

        # Pygame Mixer初期化（効果音）
        try:
            pygame.mixer.init()
            self.has_sound = True
        except:
            self.has_sound = False

        # ゲーム変数
        self.digits = 3
        self.answer = []
        self.attempts = 0
        self.current_input = []
        self.is_cpu_mode = False
        
        # CPU対戦用
        self.cpu_candidates = []
        self.cpu_secret = []

        self.setup_ui()

    def setup_ui(self):
        # --- ランキング表示 ---
        self.rank_label = tk.Label(self.root, text=self.get_ranking_text(), bg="#34495e", fg="white", font=("Arial", 9))
        self.rank_label.pack(fill="x", pady=5)

        # --- 履歴エリア ---
        self.history_area = tk.Text(self.root, height=12, width=45, state='disabled', bg="#ecf0f1")
        self.history_area.pack(pady=10)
        self.history_area.tag_configure("hit", foreground="#e74c3c", font=("Arial", 10, "bold"))
        self.history_area.tag_configure("blow", foreground="#3498db")

        # --- 入力表示 ---
        self.input_disp = tk.Label(self.root, text="---", font=("Courier", 30, "bold"), bg="#2c3e50", fg="#f1c40f")
        self.input_disp.pack(pady=10)

        # --- 数字ボタン ---
        btn_frame = tk.Frame(self.root, bg="#2c3e50")
        btn_frame.pack()
        self.num_btns = []
        for i in range(10):
            row, col = divmod(i, 5)
            btn = tk.Button(btn_frame, text=str(i), width=6, height=2, font=("Arial", 12, "bold"),
                            command=lambda n=i: self.press_number(n))
            btn.grid(row=row, column=col, padx=3, pady=3)
            self.num_btns.append(btn)

        # --- コントロール ---
        ctrl_frame = tk.Frame(self.root, bg="#2c3e50")
        ctrl_frame.pack(pady=15)
        tk.Button(ctrl_frame, text="CLEAR", width=10, command=self.clear_input).grid(row=0, column=0, padx=5)
        tk.Button(ctrl_frame, text="CHECK", width=10, bg="#2ecc71", command=self.check_answer).grid(row=0, column=1, padx=5)

        # --- メニュー（設定） ---
        menu_frame = tk.Frame(self.root, bg="#2c3e50")
        menu_frame.pack(pady=10)
        tk.Button(menu_frame, text="3桁", command=lambda: self.set_difficulty(3)).grid(row=0, column=0, padx=2)
        tk.Button(menu_frame, text="4桁", command=lambda: self.set_difficulty(4)).grid(row=0, column=1, padx=2)
        tk.Button(menu_frame, text="RANK RESET", command=self.reset_ranking, fg="red").grid(row=0, column=2, padx=10)

        # --- アニメーション用キャンバス ---
        self.canvas = tk.Canvas(self.root, width=450, height=750, highlightthickness=0, bg="#2c3e50")

    # --- ゲームロジック ---
    def set_difficulty(self, d):
        self.digits = d
        self.reset_game()
        messagebox.showinfo("設定変更", f"{d}桁モードに変更しました。")

    def press_number(self, n):
        if len(self.current_input) < self.digits and n not in self.current_input:
            self.current_input.append(n)
            self.update_display()

    def update_display(self):
        self.input_disp.config(text=" ".join(map(str, self.current_input)) if self.current_input else "---")

    def clear_input(self):
        self.current_input = []
        self.update_display()

    def calculate_hb(self, target, guess):
        h = sum(1 for i in range(len(target)) if target[i] == guess[i])
        b = sum(1 for g in guess if g in target) - h
        return h, b

    def check_answer(self):
        if len(self.current_input) != self.digits: return
        self.attempts += 1
        h, b = self.calculate_hb(self.answer, self.current_input)
        
        tag = "hit" if h > 0 else "blow" if b > 0 else None
        res_text = f"[{self.attempts}] {''.join(map(str, self.current_input))} -> {h}H {b}B\n"
        
        self.history_area.config(state='normal')
        self.history_area.insert('1.0', res_text, tag)
        self.history_area.config(state='disabled')

        if h == self.digits:
            self.save_score(self.attempts)
            self.start_celebration()
        else:
            self.clear_input()

    # --- 演出（花吹雪） ---
    def start_celebration(self):
        self.canvas.place(x=0, y=0)
        particles = []
        colors = ["#f1c40f", "#e74c3c", "#3498db", "#2ecc71", "#9b59b6"]
        for _ in range(60):
            p = self.canvas.create_rectangle(random.randint(0,450), random.randint(-200,0), 10, 10, fill=random.choice(colors))
            particles.append([p, random.uniform(-2, 2), random.uniform(3, 7)])
        
        def animate():
            moving = False
            for p_data in particles:
                self.canvas.move(p_data[0], p_data[1], p_data[2])
                if self.canvas.coords(p_data[0])[1] < 750: moving = True
            if moving: self.root.after(20, animate)
            else:
                messagebox.showinfo("CLEAR!", f"正解: {''.join(map(str, self.answer))}\n{self.attempts}手でクリア！")
                self.canvas.place_forget()
                self.canvas.delete("all")
                self.reset_game()
        animate()

    # --- データ管理 ---
    def save_score(self, s):
        with open(RANKING_FILE, "a") as f: f.write(f"{self.digits}-{s}\n")
        self.rank_label.config(text=self.get_ranking_text())

    def get_ranking_text(self):
        if not os.path.exists(RANKING_FILE): return f"【{self.digits}桁TOP3】 まだ記録がありません"
        with open(RANKING_FILE, "r") as f:
            lines = [line.strip().split('-') for line in f if '-' in line]
            scores = sorted([int(l[1]) for l in lines if int(l[0]) == self.digits])
        return f"【{self.digits}桁TOP3】 " + "  ".join([f"{i+1}位:{s}回" for i, s in enumerate(scores[:3])])

    def reset_ranking(self):
        if messagebox.askyesno("リセット", "全記録を消去しますか？"):
            if os.path.exists(RANKING_FILE): os.remove(RANKING_FILE)
            self.rank_label.config(text=self.get_ranking_text())

    def reset_game(self):
        self.answer = random.sample(range(10), self.digits)
        self.attempts = 0
        self.history_area.config(state='normal')
        self.history_area.delete('1.0', tk.END)
        self.history_area.config(state='disabled')
        self.rank_label.config(text=self.get_ranking_text())
        self.clear_input()

if __name__ == "__main__":
    root = tk.Tk()
    game = HitAndBlowUltimate(root)
    game.reset_game()
    root.mainloop()
