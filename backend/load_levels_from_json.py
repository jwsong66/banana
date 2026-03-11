#!/usr/bin/env python3
import os
import sqlite3
import json
import glob
from datetime import datetime


def load_levels(db_path, levels_dir):
    files = glob.glob(os.path.join(levels_dir, 'level_*.json'))
    if not files:
        print('No level json files found in', levels_dir)
        return

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    for f in files:
        print('Processing', f)
        with open(f, 'r', encoding='utf-8') as fh:
            data = json.load(fh)

        level_number = data.get('level_number')
        title = data.get('title')
        description = data.get('description', '')
        difficulty = data.get('difficulty', 'medium')
        reward = data.get('reward_coins', 100)
        now = datetime.now().isoformat()

        cur.execute('SELECT id FROM levels WHERE level_number = ?', (level_number,))
        row = cur.fetchone()
        if row:
            level_id = row['id']
            cur.execute(
                'UPDATE levels SET title=?, description=?, difficulty=?, reward_coins=?, updated_at=? WHERE id=?',
                (title, description, difficulty, reward, now, level_id)
            )
            print(f'Updated level {level_number} (id={level_id})')
            cur.execute('DELETE FROM questions WHERE level_id = ?', (level_id,))
        else:
            cur.execute(
                'INSERT INTO levels (level_number, title, description, difficulty, reward_coins, created_at) VALUES (?,?,?,?,?,?)',
                (level_number, title, description, difficulty, reward, now)
            )
            level_id = cur.lastrowid
            print(f'Inserted level {level_number} (id={level_id})')

        questions = data.get('questions', [])
        for q in questions:
            qtype = q.get('question_type', 'choice')
            qtext = q.get('question_text', '')
            options = json.dumps(q.get('options') or [], ensure_ascii=False)
            correct = str(q.get('correct_answer', ''))
            explanation = q.get('explanation', '')
            points = q.get('points', 10)

            cur.execute(
                'INSERT INTO questions (level_id, question_type, question_text, options, correct_answer, explanation, points, created_at) VALUES (?,?,?,?,?,?,?,?)',
                (level_id, qtype, qtext, options, correct, explanation, points, now)
            )

        conn.commit()

    conn.close()
    print('All done.')


if __name__ == '__main__':
    base = os.path.dirname(__file__)
    db = os.path.join(base, 'banana_adventure.db')
    levels_dir = os.path.join(base, 'levels')
    load_levels(db, levels_dir)
