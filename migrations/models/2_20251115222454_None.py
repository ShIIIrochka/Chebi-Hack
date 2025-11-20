from tortoise import BaseDBAsyncClient

RUN_IN_TRANSACTION = True


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS "user" (
    "id" UUID NOT NULL PRIMARY KEY,
    "email" VARCHAR(255) NOT NULL UNIQUE,
    "password" VARCHAR(255),
    "interests" JSONB NOT NULL,
    "created_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
COMMENT ON TABLE "user" IS 'Модель пользователя.';
CREATE TABLE IF NOT EXISTS "aerich" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "version" VARCHAR(255) NOT NULL,
    "app" VARCHAR(100) NOT NULL,
    "content" JSONB NOT NULL
);"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        """


MODELS_STATE = (
    "eJztlm1P2zAQx79KlFdMYlUJ4UHTNKk8THQa7QTtNsFQ5MZOa5HYIbZXKsR3n8/NU5O2QI"
    "FVTHtjJf+7s8+/s5O7syOOSSgafUES+4N1ZzMUEf0wo29aNorjQgVBokFoHFXmMRAyQb7U"
    "WoBCQbSEifATGkvKGXj+Uk13y4dxm5jRNeOOGQcwur5lXoKSU2owz3sl3TFj01id2kRBA3"
    "LC3NdJUTZcz/KK0RtFPMmHRI4M38srLVOGyS0R2Wt87QWUhHgGP8UwgdE9OYmN1u+3jz4b"
    "T9jawPN5qCJWeMcTOeIsd1eK4gbEgG1IGEmQJLhUHqbCMK1iJk0z1oJMFMlTxYWASYBUCE"
    "W2PwaK+VBby6wEg/vJrpUdVqmUIpV8zuDIUCaBxd39dFfFno1qw1KHJ62zje3dd2aXXMhh"
    "YoyGiH1vApFE01DDtQBJIkTDOsvDEUrms8wDKjh1qq8DMgO0GjU7QrdeSNhQjvSrs7OzBO"
    "P31pkhqb0MSq7v6/QSd1KTM7UB0gJhjIQY82TOiVxMsRyzEsgUU84xcylAFl+ZN0NSL0X0"
    "0ZWijvLLebez4HKXgyos+0xv8hJTX25aIRXyapUj+hi0pds+UDSUlIkGLPhKFx5owMyRED"
    "dhGevGaetnlfjh1+5B9csAExxU6PsJASoeknX8R9oiaUTml2A2slIDnIY2sofXqsEzj7fe"
    "A+6ycJJeriX0e+3T4/Ne6/TbTAmOWr1jsDhGnVTUjd1KWfJJrB/t3okFr9ZFt3NcrVTu17"
    "uwISekJPcYH3sIlz6XmZqBmSmsivGKhZ2N/F/YtRbWJA8dUXBd+pWDMED+9Rgl2KtZuMMX"
    "+dZNkRNVFcTQ0FQF2EKWad/bIgn1R/M64tSytCdGhc9DXfHiMr9w99hm8gnNoz5c1dOeFm"
    "ytzc4QVnnvbLl77v72rruvXUwmubK35PS3O70HmsXfJBGQ0hManVLIyzSM/0SjA1fjCRBT"
    "97cJcKvZfARA7bUQoLFVehWuuz4253+2uE8shayrS3we1r/RD67193L/Bzf8iPY="
)
