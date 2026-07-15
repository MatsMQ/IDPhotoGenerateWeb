from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        ALTER TABLE `images` ADD `processed_file_path` VARCHAR(500) COMMENT '处理后的文件路径';
        ALTER TABLE `images` ADD `processed_width` INT COMMENT '处理后的图像宽度';
        ALTER TABLE `images` ADD `processed_height` INT COMMENT '处理后的图像高度';
        ALTER TABLE `images` ADD `processed_filename` VARCHAR(255) COMMENT '处理后的文件名';
        ALTER TABLE `images` ADD `processed_file_size` BIGINT COMMENT '处理后的文件大小';"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        ALTER TABLE `images` DROP COLUMN `processed_file_path`;
        ALTER TABLE `images` DROP COLUMN `processed_width`;
        ALTER TABLE `images` DROP COLUMN `processed_height`;
        ALTER TABLE `images` DROP COLUMN `processed_filename`;
        ALTER TABLE `images` DROP COLUMN `processed_file_size`;"""
