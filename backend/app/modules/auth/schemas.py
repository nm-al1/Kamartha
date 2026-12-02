import re

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class LoginInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    username: str = Field(min_length=4, max_length=32, pattern=r"^[A-Za-z0-9._]+$")
    password: str = Field(min_length=1, max_length=128, repr=False)


class SetupInput(LoginInput):
    password: str = Field(min_length=8, max_length=128, repr=False)
    password_confirmation: str = Field(min_length=8, max_length=128, repr=False)
    setup_code: str = Field(min_length=1, max_length=128, repr=False)

    @model_validator(mode="after")
    def passwords_match(self):
        if self.password != self.password_confirmation:
            raise ValueError("Konfirmasi password tidak cocok.")
        return self


class ChangePasswordInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    old_password: str = Field(min_length=1, max_length=128, repr=False)
    password: str = Field(min_length=8, max_length=128, repr=False)
    password_confirmation: str = Field(min_length=8, max_length=128, repr=False)

    @model_validator(mode="after")
    def passwords_match(self):
        if self.password != self.password_confirmation:
            raise ValueError("Konfirmasi password tidak cocok.")
        return self

class StaffSignup(LoginInput):
    name: str = Field(min_length=1, max_length=100)
    whatsapp_number: str = Field(min_length=8, max_length=30)
    password: str = Field(min_length=8, max_length=128, repr=False)

    @field_validator("whatsapp_number")
    @classmethod
    def normalize_whatsapp(cls, value):
        number = re.sub(r"[\s()-]", "", value)
        if number.startswith("08"):
            number = "62" + number[1:]
        elif number.startswith("8"):
            number = "62" + number
        elif number.startswith("+"):
            number = number[1:]
        if not re.fullmatch(r"628[0-9]{7,12}", number):
            raise ValueError("Gunakan nomor WhatsApp Indonesia yang valid.")
        return "+" + number


class StaffVerification(StaffSignup):
    code: str = Field(pattern=r"^[0-9]{6}$", repr=False)
