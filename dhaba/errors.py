"""Every error that this program raises on purpose."""


class DhabaError(Exception):
    """Parent of all our errors. The app catches this one and shows it."""


class UsernameTaken(DhabaError):
    def __init__(self, username: str):
        super().__init__(f"The name {username} is already taken")


class LoginFailed(DhabaError):
    def __init__(self):
        # Never say which part was wrong. That would help an attacker.
        super().__init__("Wrong username or password")


class LoginRequired(DhabaError):
    def __init__(self):
        super().__init__("Please log in first")


class BadOrder(DhabaError):
    """The customer asked for something we cannot sell."""


class PaymentFailed(DhabaError):
    def __init__(self, order_id: int):
        self.order_id = order_id
        super().__init__(f"Payment failed for order {order_id}")
