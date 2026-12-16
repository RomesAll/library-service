# Тема: Система для работы библиотеки

# План проектирования с принципами DDD + Чистая архитектура

|Этап|Описание|
|---|---|
|**1**|Исследование бизнеса + Единый язык (процессы + глоссарий)|
|**2**|Стратегическое: деление на контексты (Каталог, Выдача, Бронь, Доступ)|
|**3**|Тактическое: инварианты, VO, агрегаты, события|
|**4**|Сборка слоёв: domain → tests → application → infrastructure → presentation|

---

## Этап 1. Исследование бизнеса + Единый язык

### Процессы

- Читатель возвращает книгу.
    
- Читатель может продлить срок.
    
- Читатель бронирует книгу.
    
- Читатель отменяет бронь.
    
- Читатель регистрируется в системе.
    
- Читатель входит в систему.
    
- Читатель оплачивает штраф, если книга испорчена/потеряна.
    
- Библиотекарь добавляет книгу.
    
- Библиотекарь добавляет экземпляр.
    
- Библиотекарь оформляет выдачу книги.
    
- Библиотекарь списывает экземпляр.
    
- Библиотекарь редактирует информацию о книге.
    
- Библиотекарь архивирует книгу.
    
- Библиотекарь добавляет филиал.
    
- Библиотекарь регистрируется в системе.
    
- Библиотекарь входит в систему.
    
- Система фиксирует просрочку.
    
- Система уведомляет, что забронированная книга доступна.
    
- Система уведомляет, что бронь истекает.
    

### Глоссарий — существительные

| Термин            | Перевод           | Описание                                                       |
| ----------------- | ----------------- | -------------------------------------------------------------- |
| `Book`            | Издание           | Описание книги                                                 |
| `AuthorName`      | Автор             | Имя автора (VO внутри `Book`; отдельной сущности `Author` нет) |
| `BookCopy`        | Экземпляр         | Физическая книга в фонде                                       |
| `InventoryNumber` | Инвентарный номер | Уникальный номер экземпляра                                    |
| `Branch`          | Филиал            | Место хранения экземпляров                                     |
| `Member`          | Читатель          | Зарегистрированный читатель (две модели: Доступ и Выдача)      |
| `Employee`        | Библиотекарь      | Сотрудник                                                      |
| `Loan`            | Выдача            | Факт выдачи экземпляра читателю                                |
| `LoanPeriod`      | Период выдачи     | Срок: дата выдачи + дедлайн                                    |
| `Reservation`     | Бронь             | Бронь на издание                                               |
| `Fine`            | Штраф             | Сумма (`Money`) за порчу/потерю                                |
| `BookStatus`      | Статус экземпляра | available / loaned / lost / written_off                        |
| `ISBN`            | ISBN              | Уникальный код издания                                         |

### Глоссарий — действия

|Метод|Перевод|Где живёт|
|---|---|---|
|`checkout()`|выдать экземпляр|`BookCopy`|
|`mark_returned()`|отметить возврат экземпляра|`BookCopy`|
|`return_copy()`|принять возврат (закрыть выдачу)|`Loan`|
|`extend()`|продлить срок|`Loan`|
|`reserve()`|забронировать|`Reservation`|
|`cancel()`|отменить бронь|`Reservation`|
|`pay_fine()`|оплатить штраф|`Loan`|
|`archive()`|архивировать издание|`Book`|
|`write_off()`|списать экземпляр|`BookCopy`|
|`register()`|зарегистрироваться|`Member` / `Employee` (access)|
|`login()`|войти в систему|`Member` / `Employee` (access)|
|`mark_overdue()`|зафиксировать просрочку|`Loan`|
|`is_overdue()`|проверка просрочки|`Loan`|

---

## Этап 2. Стратегическое проектирование — контексты

### Контекст 1: **Каталог** (Supporting)

Сценарии:

- Библиотекарь добавляет книгу
    
- Библиотекарь добавляет экземпляр
    
- Библиотекарь редактирует информацию о книге
    
- Библиотекарь архивирует книгу
    
- Библиотекарь списывает экземпляр
    
- Библиотекарь добавляет филиал
    

Модели: `Book`, `BookCopy`, `Branch`, `ISBN`, `InventoryNumber`, `AuthorName`, `Address`, `BookStatus`

### Контекст 2: **Выдача** (Core)

Сценарии:

- Библиотекарь оформляет выдачу
    
- Читатель возвращает книгу
    
- Читатель продлевает срок
    
- Читатель оплачивает штраф
    
- Система фиксирует просрочку
    

Модели: `Loan`, `LoanPeriod`, `Fine`, `Money`, `Member` (circulation)

### Контекст 3: **Бронирование** (Core)

Сценарии:

- Читатель бронирует книгу
    
- Читатель отменяет бронь
    
- Система уведомляет, что бронь истекает
    
- Система уведомляет, что забронированная книга доступна
    

Модели: `Reservation`, `ReservationStatus`

### Контекст 4: **Доступ** (Generic)

Сценарии:

- Читатель регистрируется
    
- Читатель входит
    
- Библиотекарь регистрируется
    
- Библиотекарь входит
    

Модели: `Member` (access), `Employee`, `Login`, `PasswordHash`

---

## Этап 3. Тактическое проектирование

### Инварианты

**Группа «Выдача»:**

1. Нельзя выдать экземпляр, который уже выдан.
    
2. Нельзя выдать экземпляр, который в ремонте.
    
3. Нельзя выдать экземпляр, который списан.
    
4. У читателя не может быть больше 5 книг одновременно.
    
5. Читатель с просроченными книгами не может брать новые.
    
6. Читатель с неоплаченным штрафом не может брать новые.
    
7. Нельзя выдать экземпляр, если читатель заблокирован.
    
8. Нельзя вернуть книгу, если она не выдана.
    
9. Нельзя вернуть книгу дважды.
    
10. Нельзя продлить срок, если выдача уже просрочена.
    
11. Нельзя продлить срок, если книга уже возвращена.
    
12. Продлить можно только один раз.
    
13. Просрочка фиксируется, если текущая дата > дедлайна и книга не возвращена.
    
14. Просроченная выдача не может быть продлена.
    
15. Штраф начисляется только при возврате испорченной или потерянной книги.
    
16. Штраф не может быть отрицательным или нулевым.
    
17. Нельзя оплатить штраф, если его нет.
    
18. Нельзя оплатить штраф дважды.
    

**Группа «Каталог»:**

1. ISBN валиден (13 цифр) — **формат в VO**, уникальность — **на уровне БД/репозитория**.
    
2. Нельзя архивировать книгу, если у неё есть выданные экземпляры.
    
3. Нельзя редактировать архивированную книгу.
    
4. Название не может быть пустым.
    
5. Инвентарный номер уникален — **на уровне БД/репозитория**.
    
6. Нельзя списать экземпляр, если он выдан.
    
7. Нельзя выдать списанный экземпляр.
    
8. Экземпляр ссылается на существующее издание (`book_id`).
    
9. Экземпляр привязан к филиалу (`branch_id`).
    
10. Адрес филиала не может быть пустым.
    
11. Нельзя удалить филиал, если к нему привязаны экземпляры.
    

**Группа «Бронирование»:**

12. Нельзя забронировать издание, если есть свободный экземпляр (опционально — реши).
    
13. Один читатель не может иметь больше 3 активных броней.
    
14. Нельзя забронировать одну и ту же книгу дважды.
    
15. Нельзя отменить бронь, если она не активна.
    
16. Бронь истекает, если не подтверждена в течение N дней.
    
17. Нельзя выполнить бронь, если она истекла или отменена.
    
18. Когда экземпляр возвращён — уведомить первого в очереди брони.
    
19. Бронь — **на издание (`book_id`)**, не на экземпляр. Статус `BookCopy` она не меняет.
    

**Группа «Доступ»:**

20. Логин уникален — **на уровне БД/репозитория**.
    
21. Пароль хранится только в виде хэша.
    
22. Пароль ≥ 8 символов — **проверяется в use case регистрации до хэширования**, не в домене.
    
23. Нельзя зарегистрировать пользователя с существующим логином.
    
24. Заблокированный пользователь не может войти.
    

### Агрегаты и VO

**Каталог:**

- **`Book`** (корень): `id`, `isbn` (ISBN), `title`, `authors` (list[AuthorName]), `archived`. Методы: `archive()`, `edit(title, authors)`.
    
- **`BookCopy`** (корень): `id`, `book_id`, `branch_id`, `inventory_number` (InventoryNumber), `status` (BookStatus: available / loaned / lost / written_off). Методы: `checkout()`, `mark_returned()`, `write_off()`.
    
- **`Branch`** (корень): `id`, `name`, `address` (Address). Методы: `rename()`.
    
- **VO:** `ISBN`, `InventoryNumber`, `AuthorName`, `Address`, `BookStatus` (enum).
    

**Выдача:**

- **`Loan`** (корень): `id`, `copy_id`, `member_id`, `period` (LoanPeriod), `returned_at`, `fine` (Fine | None), `fine_paid`. Методы: `return_copy()`, `extend()`, `is_overdue()`, `pay_fine()`.
    
- **`Member`** (корень, circulation): `id` (тот же `member_id`), `active_loans`, `blocked`. Методы: `can_borrow()`, `add_loan()`, `remove_loan()`, `check_limit()`.
    
- **VO:** `LoanPeriod`, `Fine`, `Money`.
    

**Бронирование:**

- **`Reservation`** (корень): `id`, `book_id`, `member_id`, `created_at`, `expires_at`, `status` (ReservationStatus: active / cancelled / expired / fulfilled). Методы: `cancel()`, `expire()`, `fulfill()`.
    
- **VO:** `ReservationStatus` (enum).
    

**Доступ:**

- **`Account`** (базовый класс): `id`, `login` (Login), `password_hash` (PasswordHash), `is_active`. Методы: `change_password()`, `verify_password()`, `deactivate()`.
    
- **`Member(Account)`** (корень): + `full_name`, `email`, `reader_card_number`, `address` (Address, опц.).
    
- **`Employee(Account)`** (корень): + `full_name`, `email`, `position`, `branch_id`.
    
- **VO:** `Login`, `PasswordHash`.
    

### Доменные события

**Каталог:**

- `BookAdded`, `BookEdited`, `BookArchived`, `BookCopyAdded`, `BookCopyWrittenOff`, `BranchAdded`
    

**Выдача:**

- `BookLoaned`, `BookReturned`, `LoanExtended`, `LoanOverdue`, `FineIssued`, `FinePaid`
    

**Бронирование:**

- `ReservationCreated`, `ReservationCancelled`, `ReservationExpired`, `ReservationFulfilled`, `ReservedBookAvailable`
    

**Доступ:**

- `MemberRegistered`, `MemberLoggedIn`, `EmployeeRegistered`, `EmployeeLoggedIn`
    

### Важные уточнения (зафиксировано)

1. **Уникальность** `ISBN`, `InventoryNumber`, `login` — на уровне БД/репозитория, не инвариант агрегата.
    
2. **Пароль ≥ 8** — в use case регистрации до хэширования.
    
3. **`Loan.return_copy()` и `BookCopy.mark_returned()`** — разные агрегаты. В одной транзакции не меняются. `Loan.return_copy()` закрывает выдачу → событие `BookReturned` → обработчик вызывает `BookCopy.mark_returned()` (eventual consistency).
    
4. **`MarkOverdueLoansUseCase`** — запускается по расписанию (шедулер), не по HTTP.
    
5. **Уведомления** — не агрегат, а побочный эффект обработки событий (`ReservedBookAvailable` → email).
    
6. **`Reservation` — на издание (`book_id`)**, статус `BookCopy` не меняет.
    
7. **`AuthorName`** — VO внутри `Book`, отдельной сущности `Author` нет.
    
8. **`Money`** — используется в `Fine`.
    

---

## Этап 4. Сборка слоёв (Clean Architecture)

Правило зависимостей: `presentation → application → domain ← infrastructure`. Domain не знает про FastAPI, Mongo, RabbitMQ.

### Шаг 1. `domain/`

- Агрегаты: `Book`, `BookCopy`, `Branch`, `Loan`, `Member` (circulation), `Reservation`, `Account`/`Member`/`Employee` (access).
    
- VO: `ISBN`, `InventoryNumber`, `AuthorName`, `Address`, `Money`, `LoanPeriod`, `Fine`, `Login`, `PasswordHash`.
    
- Enum'ы: `BookStatus`, `ReservationStatus`.
    
- Исключения: `CannotLoanError`, `LoanLimitReachedError`, `CannotExtendOverdueLoanError`, `AlreadyReturnedError`, `FineNotPaidError`, `BookArchivedError`, `CannotWriteOffLoanedCopyError`, `ReservationNotActiveError` и т.п.
    
- Интерфейсы репозиториев (ABC/Protocol): `BookRepository`, `BookCopyRepository`, `BranchRepository`, `LoanRepository`, `CirculationMemberRepository`, `ReservationRepository`, `AccessMemberRepository`, `EmployeeRepository`.
    
- Интерфейс `EventPublisher`.
    

Импорты — только стандартная библиотека.

### Шаг 2. `tests/unit/`

- `BookCopy.checkout()` — нельзя выдать выданный/списанный.
    
- `Loan.extend()` — нельзя продлить просроченную/возвращённую.
    
- `Loan.return_copy()` — нельзя вернуть дважды.
    
- `Member.can_borrow()` — лимит 5, просрочки, неоплаченный штраф, блокировка.
    
- VO: `ISBN`, `LoanPeriod.is_overdue()`, `Money`, `Fine`.
    
- `Reservation.cancel()/expire()/fulfill()` — только из активного состояния.
    

Без БД.

### Шаг 3. `application/`

- Use cases: `CheckoutBookUseCase`, `ReturnBookUseCase`, `ExtendLoanUseCase`, `PayFineUseCase`, `MarkOverdueLoansUseCase`, `CreateReservationUseCase`, `CancelReservationUseCase`, `ExpireReservationsUseCase`, `AddBookUseCase`, `AddBookCopyUseCase`, `ArchiveBookUseCase`, `WriteOffBookCopyUseCase`, `AddBranchUseCase`, `RegisterMemberUseCase`, `LoginMemberUseCase`, `RegisterEmployeeUseCase`, `LoginEmployeeUseCase`.
    
- DTO — простые dataclass'ы.
    
- Use case достаёт агрегаты через интерфейсы, вызывает методы, сохраняет, публикует события через `EventPublisher`.
    
- `UnitOfWork` (интерфейс) — опционально.
    

### Шаг 4. `infrastructure/`

- Mongo-репозитории (Motor): `MongoBookRepository`, `MongoBookCopyRepository`, `MongoBranchRepository`, `MongoLoanRepository`, `MongoCirculationMemberRepository`, `MongoReservationRepository`, `MongoAccessMemberRepository`, `MongoEmployeeRepository`.
    
- Мапперы: доменный объект ↔ Mongo-документ.
    
- `RabbitMQEventPublisher`.
    
- `config.py`.
    
- Redis — позже (кеш каталога).
    

### Шаг 5. `presentation/`

- FastAPI-роуты: `/books`, `/book-copies`, `/branches`, `/loans`, `/reservations`, `/auth/members`, `/auth/employees`.
    
- Pydantic-схемы запросов/ответов.
    
- DI в `main.py` через `Depends`.
    
- Обработка доменных исключений → HTTP-коды.
    

---

## Порядок работы

1. `domain/`
    
2. `tests/unit/`
    
3. `application/`
    
4. `infrastructure/`
    
5. `presentation/`