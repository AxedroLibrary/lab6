from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

DONE_ROLE = Qt.ItemDataRole.UserRole + 1


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Менеджер задач (0)")
        self.resize(500, 400)

        self.init_ui()
        self.connect_signals()
        self.statusBar().showMessage("Готово к работе")

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        self.task_label = QLabel("Новая задача")
        main_layout.addWidget(self.task_label)

        input_layout = QHBoxLayout()
        self.task_input = QLineEdit()
        self.task_input.setPlaceholderText("Название задачи")
        self.add_button = QPushButton("Добавить")
        input_layout.addWidget(self.task_input)
        input_layout.addWidget(self.add_button)
        main_layout.addLayout(input_layout)

        self.task_list = QListWidget()
        main_layout.addWidget(self.task_list)

        buttons_layout = QHBoxLayout()
        self.delete_button = QPushButton("Удалить")
        self.clear_button = QPushButton("Очистить всё")
        buttons_layout.addWidget(self.delete_button)
        buttons_layout.addWidget(self.clear_button)
        main_layout.addLayout(buttons_layout)

        counters_layout = QHBoxLayout()
        self.counter_label = QLabel("Количество задач: 0")
        self.completed_counter_label = QLabel("Выполнено: 0")
        counters_layout.addWidget(self.counter_label)
        counters_layout.addWidget(self.completed_counter_label)
        main_layout.addLayout(counters_layout)

        self.statusBar()

    def connect_signals(self):
        self.add_button.clicked.connect(self.add_task)
        self.task_input.returnPressed.connect(self.add_task)
        self.delete_button.clicked.connect(self.delete_task)
        self.clear_button.clicked.connect(self.clear_tasks)
        self.task_list.itemDoubleClicked.connect(self.toggle_task_done)

    def _is_done(self, item: QListWidgetItem) -> bool:
        return bool(item.data(DONE_ROLE))

    def _set_done(self, item: QListWidgetItem, done: bool):
        font = QFont(item.font())
        font.setStrikeOut(done)
        item.setFont(font)
        item.setData(DONE_ROLE, done)

    def toggle_task_done(self, item: QListWidgetItem):
        new_state = not self._is_done(item)
        self._set_done(item, new_state)
        self.update_counter()
        status_text = (
            "Задача отмечена выполненной"
            if new_state
            else "Отметка выполнения снята"
        )
        self.statusBar().showMessage(status_text)

    def add_task(self):
        text = self.task_input.text().strip()
        if text:
            self.task_list.addItem(text)
            self.task_input.clear()
            self.update_counter()
            self.statusBar().showMessage(f"Добавлена задача: {text}")
        else:
            QMessageBox.warning(self, "Ошибка", "Введите название задачи")
            self.statusBar().showMessage("Ошибка: пустое название задачи")

    def delete_task(self):
        row = self.task_list.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите задачу для удаления")
            self.statusBar().showMessage("Ошибка: задача не выбрана")
            return

        answer = QMessageBox.question(
            self,
            "Удаление",
            "Удалить выбранную задачу?",
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.task_list.takeItem(row)
            self.update_counter()
            self.statusBar().showMessage("Задача удалена")

    def clear_tasks(self):
        if self.task_list.count() == 0:
            self.statusBar().showMessage("Список задач уже пуст")
            return

        answer = QMessageBox.question(
            self,
            "Очистка списка",
            "Удалить все задачи?",
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.task_list.clear()
            self.update_counter()
            self.statusBar().showMessage("Все задачи удалены")

    def update_counter(self):
        total_count = self.task_list.count()
        completed_count = sum(
            1
            for row in range(total_count)
            if self._is_done(self.task_list.item(row))
        )
        self.counter_label.setText(f"Количество задач: {total_count}")
        self.completed_counter_label.setText(f"Выполнено: {completed_count}")
        self.setWindowTitle(f"Менеджер задач ({total_count})")