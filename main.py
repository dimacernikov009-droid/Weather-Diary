import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
from datetime import datetime

class WeatherDiaryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🌤️ Weather Diary")
        self.root.geometry("850x700")
        self.root.minsize(700, 600)

        # Данные
        self.entries = []
        self.data_file = "weather_data.json"
        
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        main = ttk.Frame(self.root, padding=15)
        main.pack(fill=tk.BOTH, expand=True)

        # 📝 Форма добавления записи
        form_frame = ttk.LabelFrame(main, text="➕ Новая запись о погоде", padding=10)
        form_frame.pack(fill=tk.X, pady=(0, 10))

        # Дата
        date_frame = ttk.Frame(form_frame)
        date_frame.pack(fill=tk.X, pady=2)
        ttk.Label(date_frame, text="📅 Дата (ГГГГ-ММ-ДД):", width=20).pack(side=tk.LEFT)
        self.date_var = tk.StringVar()
        self.date_entry = ttk.Entry(date_frame, textvariable=self.date_var, width=25)
        self.date_entry.pack(side=tk.LEFT, padx=5)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

        # Температура
        temp_frame = ttk.Frame(form_frame)
        temp_frame.pack(fill=tk.X, pady=2)
        ttk.Label(temp_frame, text="🌡️ Температура (°C):", width=20).pack(side=tk.LEFT)
        self.temp_var = tk.StringVar()
        self.temp_entry = ttk.Entry(temp_frame, textvariable=self.temp_var, width=25)
        self.temp_entry.pack(side=tk.LEFT, padx=5)

        # Описание погоды
        desc_frame = ttk.Frame(form_frame)
        desc_frame.pack(fill=tk.X, pady=2)
        ttk.Label(desc_frame, text="📝 Описание:", width=20).pack(side=tk.LEFT, anchor="nw")
        self.desc_text = tk.Text(desc_frame, height=3, width=50)
        self.desc_text.pack(side=tk.LEFT, padx=5, pady=2)

        # Осадки
        precip_frame = ttk.Frame(form_frame)
        precip_frame.pack(fill=tk.X, pady=5)
        ttk.Label(precip_frame, text="🌧️ Осадки:", width=20).pack(side=tk.LEFT)
        self.precip_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(precip_frame, text="Да, были осадки", variable=self.precip_var).pack(side=tk.LEFT)

        # Кнопка добавления
        ttk.Button(form_frame, text="✨ Добавить запись", command=self.add_entry).pack(pady=10)

        # 🔍 Фильтрация
        filter_frame = ttk.LabelFrame(main, text="🔍 Фильтр записей", padding=10)
        filter_frame.pack(fill=tk.X, pady=5)

        filter_inner = ttk.Frame(filter_frame)
        filter_inner.pack(fill=tk.X)

        # По дате
        ttk.Label(filter_inner, text="📅 Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, padx=5, sticky="e")
        self.filter_date = ttk.Entry(filter_inner, width=15)
        self.filter_date.grid(row=0, column=1, padx=5)
        self.filter_date.insert(0, datetime.now().strftime("%Y-%m-%d"))

        # По температуре
        ttk.Label(filter_inner, text="🌡️ Температура > (°C):").grid(row=0, column=2, padx=5, sticky="e")
        self.filter_temp = ttk.Entry(filter_inner, width=10)
        self.filter_temp.grid(row=0, column=3, padx=5)

        # Кнопки фильтра
        ttk.Button(filter_inner, text="🔎 Применить", command=self.apply_filter).grid(row=0, column=4, padx=10)
        ttk.Button(filter_inner, text="🔄 Сбросить", command=self.reset_filter).grid(row=0, column=5, padx=5)

        # 📊 Таблица записей
        table_frame = ttk.LabelFrame(main, text="📋 Записи дневника", padding=5)
        table_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        columns = ("date", "temp", "precip", "desc")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
        
        self.table.heading("date", text="📅 Дата")
        self.table.heading("temp", text="🌡️ Темп. (°C)")
        self.table.heading("precip", text="🌧️ Осадки")
        self.table.heading("desc", text="📝 Описание")
        
        self.table.column("date", width=100, anchor="center")
        self.table.column("temp", width=80, anchor="center")
        self.table.column("precip", width=80, anchor="center")
        self.table.column("desc", width=400)

        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        
        self.table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Кнопки управления данными
        btn_frame = ttk.Frame(main)
        btn_frame.pack(fill=tk.X, pady=5)
        ttk.Button(btn_frame, text="💾 Сохранить в JSON", command=self.save_data_manual).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📂 Загрузить из JSON", command=self.load_data_manual).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑️ Удалить выбранное", command=self.delete_selected).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🧹 Очистить всё", command=self.clear_all).pack(side=tk.LEFT, padx=5)

        # Статус бар
        self.status_var = tk.StringVar(value="Готов к работе")
        ttk.Label(main, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W).pack(fill=tk.X, pady=(10, 0))

        # Привязка событий
        self.temp_entry.bind('<KeyRelease>', self.validate_temp_input)

    def validate_temp_input(self, event=None):
        """Разрешаем только цифры, точку и минус"""
        val = self.temp_var.get()
        cleaned = ''.join(c for c in val if c.isdigit() or c in '.-')
        # Оставляем только один минус в начале и одну точку
        if cleaned.count('-') > 1 or (cleaned.count('-') == 1 and cleaned[0] != '-'):
            cleaned = cleaned.replace('-', '')
        if cleaned.count('.') > 1:
            parts = cleaned.split('.')
            cleaned = parts[0] + '.' + ''.join(parts[1:])
        if val != cleaned:
            self.temp_var.set(cleaned)

    def validate_date(self, date_str):
        """Проверка формата даты ГГГГ-ММ-ДД"""
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def validate_input(self):
        """5. Проверка корректности ввода"""
        date = self.date_var.get().strip()
        temp = self.temp_var.get().strip()
        desc = self.desc_text.get("1.0", tk.END).strip()

        errors = []

        # Проверка даты
        if not date:
            errors.append("• Поле даты не заполнено")
        elif not self.validate_date(date):
            errors.append("• Дата должна быть в формате ГГГГ-ММ-ДД (например, 2026-05-05)")

        # Проверка температуры
        if not temp:
            errors.append("• Поле температуры не заполнено")
        else:
            try:
                float(temp)
            except ValueError:
                errors.append("• Температура должна быть числом (например, -5.5 или 23)")

        # Проверка описания
        if not desc:
            errors.append("• Описание погоды не может быть пустым")

        if errors:
            messagebox.showerror("Ошибка ввода", "Исправьте следующие ошибки:\n\n" + "\n".join(errors))
            return False
        return True

    def add_entry(self):
        """Добавление новой записи"""
        if not self.validate_input():
            return

        # Сбор данных
        entry = {
            "date": self.date_var.get().strip(),
            "temperature": float(self.temp_var.get().strip()),
            "description": self.desc_text.get("1.0", tk.END).strip(),
            "precipitation": self.precip_var.get(),
            "created_at": datetime.now().isoformat()
        }

        self.entries.append(entry)
        self.update_table()
        self.save_data()  # Автосохранение
        
        # Очистка формы
        self.date_var.set(datetime.now().strftime("%Y-%m-%d"))
        self.temp_var.set("")
        self.desc_text.delete("1.0", tk.END)
        self.precip_var.set(False)
        
        self.status_var.set(f"✓ Запись от {entry['date']} добавлена")
        messagebox.showinfo("Успех", "Запись о погоде успешно добавлена! 🎉")

    def update_table(self, data=None):
        """Обновление таблицы"""
        for item in self.table.get_children():
            self.table.delete(item)
        
        items = data if data is not None else self.entries
        # Сортировка по дате (новые сверху)
        for entry in sorted(items, key=lambda x: x["date"], reverse=True):
            precip_str = "✅ Да" if entry["precipitation"] else "❌ Нет"
            self.table.insert("", "end", values=(
                entry["date"],
                f"{entry['temperature']:+.1f}",
                precip_str,
                entry["description"]
            ))

    def apply_filter(self):
        """3. Фильтрация записей"""
        filter_date = self.filter_date.get().strip()
        filter_temp = self.filter_temp.get().strip()

        filtered = self.entries.copy()

        # Фильтр по дате
        if filter_date:
            if not self.validate_date(filter_date):
                messagebox.showwarning("Ошибка фильтра", "Дата в фильтре должна быть в формате ГГГГ-ММ-ДД")
                return
            filtered = [e for e in filtered if e["date"] == filter_date]
            self.status_var.set(f"🔍 Показаны записи за {filter_date}")

        # Фильтр по температуре
        if filter_temp:
            try:
                temp_threshold = float(filter_temp)
                filtered = [e for e in filtered if e["temperature"] > temp_threshold]
                self.status_var.set(f"🔍 Показаны записи с температурой > {temp_threshold}°C")
            except ValueError:
                messagebox.showwarning("Ошибка фильтра", "Температура в фильтре должна быть числом")
                return

        self.update_table(filtered)
        if not filtered:
            messagebox.showinfo("Результат", "По заданным фильтрам записей не найдено")

    def reset_filter(self):
        """Сброс фильтров"""
        self.filter_date.delete(0, tk.END)
        self.filter_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.filter_temp.delete(0, tk.END)
        self.update_table()
        self.status_var.set("🔄 Фильтры сброшены, показаны все записи")

    def save_data(self):
        """4. Автосохранение в JSON"""
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(self.entries, f, ensure_ascii=False, indent=2)
        except Exception as e:
            self.status_var.set(f"⚠️ Ошибка сохранения: {e}")

    def save_data_manual(self):
        """Ручное сохранение в выбранный файл"""
        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if path:
            try:
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(self.entries, f, ensure_ascii=False, indent=2)
                messagebox.showinfo("Успех", "Данные сохранены в файл! 💾")
                self.status_var.set(f"✓ Сохранено в {os.path.basename(path)}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить:\n{e}")

    def load_data_manual(self):
        """Загрузка из выбранного файла"""
        path = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if path:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, list):
                    self.entries = loaded
                    self.update_table()
                    messagebox.showinfo("Успех", "Данные загружены! 📂")
                    self.status_var.set(f"✓ Загружено {len(self.entries)} записей")
                else:
                    raise ValueError("Неверный формат файла")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить:\n{e}")

    def load_data(self):
        """Автозагрузка при старте"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    self.entries = json.load(f)
                self.update_table()
                self.status_var.set(f"✓ Загружено {len(self.entries)} записей из {self.data_file}")
            except Exception:
                self.status_var.set("⚠️ Не удалось загрузить сохранённые данные")

    def delete_selected(self):
        """Удаление выбранной записи"""
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите запись для удаления")
            return
        
        if messagebox.askyesno("Подтверждение", "Удалить выбранную запись?"):
            # Находим индекс записи по значению даты и описания
            item = self.table.item(selected[0])["values"]
            for i, entry in enumerate(self.entries):
                if entry["date"] == item[0] and entry["description"] == item[3]:
                    del self.entries[i]
                    break
            self.update_table()
            self.save_data()
            self.status_var.set("🗑️ Запись удалена")

    def clear_all(self):
        """Очистка всех записей"""
        if messagebox.askyesno("⚠️ Внимание", "Вы уверены, что хотите удалить ВСЕ записи?\nЭто действие нельзя отменить."):
            if messagebox.askyesno("Последнее предупреждение", "Точно удалить всё?"):
                self.entries = []
                self.update_table()
                self.save_data()
                self.status_var.set("🧹 Все записи удалены")

    def on_closing(self):
        """Сохранение перед закрытием"""
        self.save_data()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherDiaryApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()