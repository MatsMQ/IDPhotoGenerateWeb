from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        -- 检查并添加 is_active 列
        SET @dbname = DATABASE();
        SET @tablename = 'users';
        
        -- is_active
        SET @preparedStatement = (SELECT IF(
          (
            SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
            WHERE
              (table_schema = @dbname)
              AND (table_name = @tablename)
              AND (column_name = 'is_active')
          ) > 0,
          'SELECT 1',
          'ALTER TABLE `users` ADD COLUMN `is_active` BOOL NOT NULL COMMENT ''账户是否激活'' DEFAULT 1'
        ));
        PREPARE stmt FROM @preparedStatement;
        EXECUTE stmt;
        DEALLOCATE PREPARE stmt;
        
        -- is_verified
        SET @preparedStatement = (SELECT IF(
          (
            SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
            WHERE
              (table_schema = @dbname)
              AND (table_name = @tablename)
              AND (column_name = 'is_verified')
          ) > 0,
          'SELECT 1',
          'ALTER TABLE `users` ADD COLUMN `is_verified` BOOL NOT NULL COMMENT ''邮箱是否已验证'' DEFAULT 0'
        ));
        PREPARE stmt FROM @preparedStatement;
        EXECUTE stmt;
        DEALLOCATE PREPARE stmt;
        
        -- verification_token
        SET @preparedStatement = (SELECT IF(
          (
            SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
            WHERE
              (table_schema = @dbname)
              AND (table_name = @tablename)
              AND (column_name = 'verification_token')
          ) > 0,
          'SELECT 1',
          'ALTER TABLE `users` ADD COLUMN `verification_token` VARCHAR(255) COMMENT ''邮箱验证令牌'''
        ));
        PREPARE stmt FROM @preparedStatement;
        EXECUTE stmt;
        DEALLOCATE PREPARE stmt;
        
        -- verification_token_expires
        SET @preparedStatement = (SELECT IF(
          (
            SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
            WHERE
              (table_schema = @dbname)
              AND (table_name = @tablename)
              AND (column_name = 'verification_token_expires')
          ) > 0,
          'SELECT 1',
          'ALTER TABLE `users` ADD COLUMN `verification_token_expires` DATETIME(6) COMMENT ''验证令牌过期时间'''
        ));
        PREPARE stmt FROM @preparedStatement;
        EXECUTE stmt;
        DEALLOCATE PREPARE stmt;
        
        -- reset_password_token
        SET @preparedStatement = (SELECT IF(
          (
            SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
            WHERE
              (table_schema = @dbname)
              AND (table_name = @tablename)
              AND (column_name = 'reset_password_token')
          ) > 0,
          'SELECT 1',
          'ALTER TABLE `users` ADD COLUMN `reset_password_token` VARCHAR(255) COMMENT ''密码重置令牌'''
        ));
        PREPARE stmt FROM @preparedStatement;
        EXECUTE stmt;
        DEALLOCATE PREPARE stmt;
        
        -- reset_password_token_expires
        SET @preparedStatement = (SELECT IF(
          (
            SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
            WHERE
              (table_schema = @dbname)
              AND (table_name = @tablename)
              AND (column_name = 'reset_password_token_expires')
          ) > 0,
          'SELECT 1',
          'ALTER TABLE `users` ADD COLUMN `reset_password_token_expires` DATETIME(6) COMMENT ''重置令牌过期时间'''
        ));
        PREPARE stmt FROM @preparedStatement;
        EXECUTE stmt;
        DEALLOCATE PREPARE stmt;
        
        -- username
        SET @preparedStatement = (SELECT IF(
          (
            SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
            WHERE
              (table_schema = @dbname)
              AND (table_name = @tablename)
              AND (column_name = 'username')
          ) > 0,
          'SELECT 1',
          'ALTER TABLE `users` ADD COLUMN `username` VARCHAR(100) COMMENT ''用户名'''
        ));
        PREPARE stmt FROM @preparedStatement;
        EXECUTE stmt;
        DEALLOCATE PREPARE stmt;
        
        -- created_at
        SET @preparedStatement = (SELECT IF(
          (
            SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
            WHERE
              (table_schema = @dbname)
              AND (table_name = @tablename)
              AND (column_name = 'created_at')
          ) > 0,
          'SELECT 1',
          'ALTER TABLE `users` ADD COLUMN `created_at` DATETIME(6) NOT NULL COMMENT ''创建时间'' DEFAULT CURRENT_TIMESTAMP(6)'
        ));
        PREPARE stmt FROM @preparedStatement;
        EXECUTE stmt;
        DEALLOCATE PREPARE stmt;
        
        -- updated_at
        SET @preparedStatement = (SELECT IF(
          (
            SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
            WHERE
              (table_schema = @dbname)
              AND (table_name = @tablename)
              AND (column_name = 'updated_at')
          ) > 0,
          'SELECT 1',
          'ALTER TABLE `users` ADD COLUMN `updated_at` DATETIME(6) NOT NULL COMMENT ''更新时间'' DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6)'
        ));
        PREPARE stmt FROM @preparedStatement;
        EXECUTE stmt;
        DEALLOCATE PREPARE stmt;
        
        -- last_login
        SET @preparedStatement = (SELECT IF(
          (
            SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
            WHERE
              (table_schema = @dbname)
              AND (table_name = @tablename)
              AND (column_name = 'last_login')
          ) > 0,
          'SELECT 1',
          'ALTER TABLE `users` ADD COLUMN `last_login` DATETIME(6) COMMENT ''最后登录时间'''
        ));
        PREPARE stmt FROM @preparedStatement;
        EXECUTE stmt;
        DEALLOCATE PREPARE stmt;
"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        ALTER TABLE `users` 
        DROP COLUMN `is_active`,
        DROP COLUMN `is_verified`,
        DROP COLUMN `verification_token`,
        DROP COLUMN `verification_token_expires`,
        DROP COLUMN `reset_password_token`,
        DROP COLUMN `reset_password_token_expires`,
        DROP COLUMN `username`,
        DROP COLUMN `created_at`,
        DROP COLUMN `updated_at`,
        DROP COLUMN `last_login`;"""