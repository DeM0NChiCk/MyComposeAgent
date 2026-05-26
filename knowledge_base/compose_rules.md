# Jetpack Compose Best Practices & Guidelines

## 1. Unidirectional Data Flow (UDF) - Однонаправленный поток данных
- Состояние (State) всегда спускается сверху вниз (от ViewModel к Composable).
- События (Events) всегда поднимаются снизу вверх (от Composable к ViewModel через лямбды).
- **Правильно:** `fun UserScreen(state: UserState, onNameChange: (String) -> Unit)`
- **Неправильно:** Передавать ViewModel прямо в переиспользуемый UI-компонент.

## 2. State Management & Configuration Changes (Управление состоянием)
- Никогда не используйте изменяемые переменные (`var`) для хранения состояния без `remember` и `mutableStateOf`.
- **Правильно:** `var text by remember { mutableStateOf("") }`
- State hoisting (Поднятие состояния): Компоненты UI должны быть stateless (без состояния). Передавайте состояние и лямбды для событий сверху вниз.
- Обычный `remember` теряет данные при повороте экрана.
- Для сохранения состояния при смене конфигурации (поворот экрана, смена темы) ОБЯЗАТЕЛЬНО используйте `rememberSaveable`.

## 3. Modifiers (Модификаторы)
- Всегда передавайте `modifier: Modifier = Modifier` в качестве параметра по умолчанию в ваши Composable функции. Это позволяет вызывающей стороне настраивать размер, отступы и поведение.
- Порядок модификаторов имеет значение! `Modifier.padding(16.dp).background(Color.Red)` отличается от `Modifier.background(Color.Red).padding(16.dp)`.
- Порядок модификаторов КРИТИЧЕСКИ ВАЖЕН! Сначала размер (`fillMaxWidth()`), затем отступы внешние (`padding`), затем фон (`background`), затем отступы внутренние.

## 4. Recomposition (Рекомпозиция)
- Избегайте тяжелых вычислений внутри Composable функций. Если вычисление необходимо, оборачивайте его в `remember`.
- Используйте `LazyColumn` и `LazyRow` для списков вместо обычного `Column` + `verticalScroll`, если элементов больше 10, чтобы не рендерить то, что не видно на экране.

## 5. Architecure (Архитектура)
- UI-слой (Compose) не должен содержать бизнес-логики.
- Экраны должны получать данные из ViewModel через `StateFlow` или `LiveData` (с использованием `collectAsState()`).

## 6. Side Effects (Побочные эффекты)
- Никогда не запускайте корутины и не делайте сетевые запросы прямо в теле Composable функции (это вызовет баги при рекомпозиции).
- Для вызова suspend-функций при первом запуске экрана используйте `LaunchedEffect(Unit)`.
- Для запуска корутин по клику кнопки используйте `val scope = rememberCoroutineScope()`.

## 7. Оптимизация списков (Lazy Lists)
- Всегда используйте параметр `key` внутри `items` в `LazyColumn` или `LazyRow`. Это кардинально улучшает производительность при удалении или добавлении элементов.
- **Пример:** `items(items = users, key = { it.id }) { user -> UserItem(user) }`

