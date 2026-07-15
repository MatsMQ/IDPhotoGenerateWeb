from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS `images` (
    `id` INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
    `original_filename` VARCHAR(255) NOT NULL COMMENT '原始文件名',
    `stored_filename` VARCHAR(255) NOT NULL UNIQUE COMMENT '存储文件名',
    `file_path` VARCHAR(500) NOT NULL COMMENT '文件存储路径',
    `file_size` BIGINT NOT NULL COMMENT '文件大小（字节）',
    `file_format` VARCHAR(20) NOT NULL COMMENT '文件格式（jpg, png等）',
    `file_hash` VARCHAR(64) NOT NULL COMMENT '文件MD5哈希值',
    `mime_type` VARCHAR(100) NOT NULL COMMENT 'MIME类型',
    `width` INT COMMENT '图像宽度',
    `height` INT COMMENT '图像高度',
    `status` VARCHAR(10) NOT NULL COMMENT '处理状态' DEFAULT 'pending',
    `created_at` DATETIME(6) NOT NULL COMMENT '创建时间' DEFAULT CURRENT_TIMESTAMP(6),
    `updated_at` DATETIME(6) NOT NULL COMMENT '更新时间' DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    `user_id` INT NOT NULL COMMENT '上传用户',
    CONSTRAINT `fk_images_users_8c61a43f` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) CHARACTER SET utf8mb4 COMMENT='图像模型';
        CREATE TABLE IF NOT EXISTS `process_histories` (
    `id` INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
    `process_type` VARCHAR(10) NOT NULL COMMENT '处理类型',
    `process_params` JSON NOT NULL COMMENT '处理参数（JSON格式）',
    `result_path` VARCHAR(500) NOT NULL COMMENT '处理结果文件路径',
    `result_size` BIGINT COMMENT '结果文件大小',
    `processing_time` DOUBLE NOT NULL COMMENT '处理耗时（秒）',
    `success` BOOL NOT NULL COMMENT '是否成功',
    `error_message` LONGTEXT COMMENT '错误信息',
    `created_at` DATETIME(6) NOT NULL COMMENT '创建时间' DEFAULT CURRENT_TIMESTAMP(6),
    `image_id` INT NOT NULL COMMENT '所属图像',
    `user_id` INT NOT NULL COMMENT '操作用户',
    CONSTRAINT `fk_process__images_8011b680` FOREIGN KEY (`image_id`) REFERENCES `images` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_process__users_80acafad` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) CHARACTER SET utf8mb4;
        CREATE TABLE IF NOT EXISTS `users` (
    `id` INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
    `email` VARCHAR(255) NOT NULL UNIQUE,
    `hashed_password` VARCHAR(255) NOT NULL,
    `is_admin` BOOL NOT NULL COMMENT '是否为管理员' DEFAULT 0
) CHARACTER SET utf8mb4;"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        DROP TABLE IF EXISTS `process_histories`;
        DROP TABLE IF EXISTS `users`;
        DROP TABLE IF EXISTS `images`;"""
