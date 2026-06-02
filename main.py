from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

# Инициализируем FastAPI приложение
app = FastAPI()

# Словарь для хранения данных в кошельке
# Ключ - название кошелька, значение - баланс

BALANCE = {}


class OperationRequests(BaseModel):
    wallet_name: str = Field(..., max_length=127)
    amount: float
    description: str | None = Field(None, max_length=255)

    # Валидатор для проверки что сумма положительная
    @field_validator('amount')
    def amount_must_be_positive(cls, v: float) -> float:
        # Проверяем что значение больше нуля
        if v <= 0:
            raise ValueError("Amount must be positive")
        # Возвращаем значение если всё ок
        return v
    
    @field_validator('wallet_name')
    def wallet_name_not_emp(cls, v: str) -> str:
        # Убираем пробелы по краям
        v = v.strip()
        # Проверяем что строка не пустая
        if not v:
            raise ValueError("Wallet name cannot be empty")
        # Возвращаем очищенное значение
        return v


class CreateWalletRequest(BaseModel):
    name: str = Field(..., max_length=127)
    initial_balance: float = 0

    @field_validator('name')
    def wallet_name_not_emp(cls, v: str) -> str:
        # Убираем пробелы по краям
        v = v.strip()
        # Проверяем что строка не пустая
        if not v:
            raise ValueError("Wallet name cannot be empty")
        # Возвращаем очищенное значение
        return v
    
    @field_validator('initial_balance')
    def balance_not_negative(cls, v: float) -> float:
        # Проверяем что значение больше нуля
        if v < 0:
            raise ValueError("Initial balance cannot be negative")
        # Возвращаем значение если всё ок
        return v

# Делаем ручку для возвращения балансов
@app.get("/balance")
def get_balance(wallet_name: str | None = None):
    # Если имя кошелька не указано - считаем общий баланс
    if wallet_name is None:
        return{"total_balance": sum(BALANCE.values())}
    # Проверяем существует ли указанный кошелёк
    if wallet_name not in BALANCE:
        raise HTTPException(
            status_code=404,
            detail=f"Wallet '{wallet_name}' not found"
        )
    # Возвращаем баланс указанного кошелька
    return {"wallet": wallet_name, "balance": BALANCE[wallet_name]}



@app.post("/wallet/{name}")
def creat_wallet(wallet: CreateWalletRequests):
    # Проверяем не существует ли  уже такой кошелёк
    if wallet.name in BALANCE:
        raise HTTPException(
            status_code=400,
            detail=f"Wallet '{wallet.name}' already exists"
            )
    # Создаём новый кошелёк с начальным балансом
    BALANCE[wallet.name] = wallet.initial_balance
    # Возвращаем информацию о созданном кошельке
    return {
        "message": f"Wallet '{wallet.name}' created",
        "wallet": wallet.name,
        "balance": BALANCE[wallet.name]
    }


@app.post("/operation/income")
def add_income(operation: OperationRequests):
    # Проверяем существует ли кошелёк
    if operation.wallet_name not in BALANCE:
        raise HTTPException(
            status_code=400,
            details=f"Wallet '{operation.wallet_name}' not found"
        )
    # Добавляем доход к балансу кошелька
    BALANCE[operation.wallet_name] += operation.amount
    # Возвраащем информацию об операции
    return {
    "message": "Income added",
    "wallet": operation.wallet_name,
    "amount": operation.amount,
    "description": operation.description,
    "new_balance": BALANCE[operation.wallet_name]
    }

@app.post("/operations/expense")
def add_expense(operation: OperationRequests):
   # Проверяем существует ли кошелёк
    if operation.wallet_name not in BALANCE:
        raise HTTPException(
            status_code=400,
            details=f"Wallet '{operation.wallet_name}' not found"
        )
    # Проверяем что сумма положительная
    if operation.amount <= 0:
        raise HTTPException(
            status_code=400,
            detail="Amount must be positive"
        )
    # Проверяем достаточно ли средств в кошельке
    if BALANCE[operation.wallet_name] < operation.amount:
        raise HTTPException(
            status_code=400,
            detail=f"Insufficient founds. Available: {BALANCE[operation.wallet_name]}"
        )
    # Вычитаем расход из баланса кошелька
    BALANCE[operation.wallet_name] -= operation.amount
    # Возвращаем информацию об операции
    return {
    "message": "Expense added",
    "wallet": operation.wallet_name,
    "amount": operation.amount,
    "description": operation.description,
    "new_balance": BALANCE[operation.wallet_name]
    }
