from flask import Flask, render_template, request, redirect, url_for
import json
import os

app = Flask(__name__)

# Файл для сохранения задач
TASKS_FILE = 'tasks.json'

def load_tasks():
    """Загружает задачи из файла"""
    if os.path.exists(TASKS_FILE):
        try:
            with open(TASKS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, Exception):
            return []
    return []

def save_tasks():
    """Сохраняет задачи в файл"""
    try:
        with open(TASKS_FILE, 'w', encoding='utf-8') as f:
            json.dump(tasks, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Ошибка при сохранении задач: {e}")

# Загружаем задачи при старте приложения
tasks = load_tasks()

@app.route("/")
def index():
    filter_type = request.args.get('filter', 'all')
    filtered_tasks = tasks

    if filter_type == 'active':
        filtered_tasks = [task for task in tasks if not task['done']]
    elif filter_type == 'completed':
        filtered_tasks = [task for task in tasks if task['done']]

    return render_template("index.html", tasks=filtered_tasks, filter_type=filter_type)

@app.route("/add", methods=["POST"])
def add():
    task_text = request.form.get("task")
    priority = request.form.get("priority", "medium")
    if task_text:
        tasks.append({
            "text": task_text,
            "done": False,
            "priority": priority,
            "id": len(tasks)  # Добавляем уникальный ID
        })
        save_tasks()  # Сохраняем после изменения
    return redirect(url_for("index"))

@app.route("/delete/<int:task_id>")
def delete(task_id):
    # Ищем задачу по ID
    global tasks
    tasks = [task for task in tasks if task['id'] != task_id]
    save_tasks()  # Сохраняем после изменения
    return redirect(url_for("index"))

@app.route("/toggle/<int:task_id>")
def toggle(task_id):
    for task in tasks:
        if task['id'] == task_id:
            task["done"] = not task["done"]
            save_tasks()  # Сохраняем после изменения
            break
    return redirect(url_for("index"))

@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit(task_id):
    for task in tasks:
        if task['id'] == task_id:
            if request.method == "POST":
                new_text = request.form.get("task")
                new_priority = request.form.get("priority", "medium")
                if new_text:
                    task["text"] = new_text
                    task["priority"] = new_priority
                    save_tasks()  # Сохраняем после изменения
                    return redirect(url_for("index"))
            return render_template("edit.html", task=task, task_id=task_id)
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)