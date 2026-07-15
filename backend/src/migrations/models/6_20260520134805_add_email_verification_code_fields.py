from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        ALTER TABLE `users` ADD `email_verification_code` VARCHAR(6) COMMENT '邮箱验证码';
        ALTER TABLE `users` ADD `email_verification_code_expires` DATETIME(6) COMMENT '验证码过期时间';"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        ALTER TABLE `users` DROP COLUMN `email_verification_code`;
        ALTER TABLE `users` DROP COLUMN `email_verification_code_expires`;"""
