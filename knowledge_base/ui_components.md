\# Material Design 3 \& Compose UI Guidelines



\## 1. Текст и Типографика (Typography)

\- Не хардкодьте цвета и размеры. Используйте токены Material 3.

\- Для заголовков: `style = MaterialTheme.typography.headlineMedium`

\- Для обычного текста: `style = MaterialTheme.typography.bodyLarge`

\- Цвета: `color = MaterialTheme.colorScheme.onSurface` или `primary`.

\- Никогда не хардкодьте цвета и размеры шрифтов напрямую.

\- \*\*Правильно:\*\* `Text(text = "Заголовок", style = MaterialTheme.typography.titleLarge, color = MaterialTheme.colorScheme.onSurface)`

\- \*\*Неправильно:\*\* `Text(text = "Заголовок", fontSize = 24.sp, color = Color.Black)`



\## 2. Кнопки (Buttons)

\- Для главных действий на экране используйте `Button`.

\- Для второстепенных действий (например, "Отмена") используйте `OutlinedButton` или `TextButton`.

\- Текст внутри кнопки всегда пишется с заглавной буквы.



\## 3. Ввод данных (TextFields)

\- Для полей ввода используйте `OutlinedTextField`.

\- Обязательно обрабатывайте `keyboardOptions` (например, `keyboardType = KeyboardType.Email` или `ImeAction.Next`).

\- Добавляйте `label` (подсказку), чтобы пользователь понимал, что вводить: `label = { Text("Имя") }`.



\## 4. Иконки и Изображения

\- Для стандартных иконок используйте `Icon(imageVector = Icons.Default.Favorite, contentDescription = "Лайк")`.

\- `contentDescription` ОБЯЗАТЕЛЕН для Accessibility (доступности для слабовидящих), если иконка несет смысловую нагрузку. Если это просто декор — ставьте `contentDescription = null`.



\## 5. Каркас и Верстка (Scaffold \& Layouts)

\- Любой полноценный экран должен быть обернут в `Scaffold`.

\- `Scaffold` выдает `PaddingValues` (отступы для контента). ИХ ОБЯЗАТЕЛЬНО нужно применять к внутреннему элементу (например, `Modifier.padding(innerPadding)`), иначе контент залезет под системные панели или AppBar.

\- Главный экран должен использовать `Scaffold`. 

\- `PaddingValues`, которые возвращает `Scaffold`, должны быть применены к корневому контейнеру (например, `Column(modifier = Modifier.padding(innerPadding))`).

\- Используйте `Arrangement.SpaceBetween` в `Row` для расталкивания элементов по краям.

\- Используйте `Alignment.Center` в `Box` для центрирования поверх друг друга.

