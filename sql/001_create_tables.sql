-- Active: 1778469378703@@121.5.156.230@3306@vladimir
-- ============================================================
-- Vladimir's Cabin — Database Schema
-- MySQL 8.0+ / InnoDB / utf8mb4
-- ============================================================

-- 1. 用户表
CREATE TABLE IF NOT EXISTS `users` (
    `id`         INT           NOT NULL AUTO_INCREMENT,
    `openid`     VARCHAR(64)   NOT NULL COMMENT '微信 openid',
    `nickname`   VARCHAR(64)   DEFAULT NULL COMMENT '用户昵称',
    `avatar_url` VARCHAR(512)  DEFAULT NULL COMMENT '头像 URL',
    `created_at` DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_openid` (`openid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='微信小程序用户';


-- 2. 账单表
CREATE TABLE IF NOT EXISTS `bills` (
    `id`         INT           NOT NULL AUTO_INCREMENT,
    `title`      VARCHAR(128)  NOT NULL COMMENT '账单标题',
    `status`     VARCHAR(16)   NOT NULL DEFAULT 'active' COMMENT '状态: active / closed',
    `creator_id` INT           NOT NULL COMMENT '创建者',
    `created_at` DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    `ended_at`   DATETIME      DEFAULT NULL COMMENT '结束时间',
    PRIMARY KEY (`id`),
    KEY `idx_creator` (`creator_id`),
    KEY `idx_status` (`status`),
    CONSTRAINT `fk_bills_creator` FOREIGN KEY (`creator_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='账单';


-- 3. 账单成员表
CREATE TABLE IF NOT EXISTS `bill_members` (
    `id`         INT       NOT NULL AUTO_INCREMENT,
    `bill_id`    INT       NOT NULL COMMENT '账单 ID',
    `user_id`    INT       NOT NULL COMMENT '用户 ID',
    `joined_at`  DATETIME  NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '加入时间',
    `created_at` DATETIME  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME  NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_bill_user` (`bill_id`, `user_id`),
    KEY `idx_user` (`user_id`),
    CONSTRAINT `fk_bill_members_bill` FOREIGN KEY (`bill_id`) REFERENCES `bills` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_bill_members_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='账单成员';


-- 4. 账单记录表（消费 / 游戏）
CREATE TABLE IF NOT EXISTS `bill_records` (
    `id`           INT            NOT NULL AUTO_INCREMENT,
    `bill_id`      INT            NOT NULL COMMENT '所属账单 ID',
    `type`         VARCHAR(16)    NOT NULL COMMENT '记录类型: expense / game',
    `category`     VARCHAR(32)    NOT NULL COMMENT '类别: food/accommodation/transport/ticket 或 mahjong/texas_holdem/gan_deng_yan',
    `title`        VARCHAR(256)   NOT NULL COMMENT '记录标题',
    `note`         TEXT           DEFAULT NULL COMMENT '备注',
    `total_amount` DECIMAL(10, 2) DEFAULT NULL COMMENT '消费总额（仅 type=expense 时使用）',
    `payer_id`     INT            DEFAULT NULL COMMENT '付款人（仅 type=expense 时使用）',
    `game_data`    JSON           DEFAULT NULL COMMENT '游戏轮次详情（仅 type=game 时使用）',
    `creator_id`   INT            NOT NULL COMMENT '记录创建者',
    `created_at`   DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at`   DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_bill` (`bill_id`),
    KEY `idx_payer` (`payer_id`),
    KEY `idx_creator` (`creator_id`),
    CONSTRAINT `fk_records_bill`   FOREIGN KEY (`bill_id`)    REFERENCES `bills` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_records_payer`  FOREIGN KEY (`payer_id`)   REFERENCES `users` (`id`) ON DELETE SET NULL,
    CONSTRAINT `fk_records_creator` FOREIGN KEY (`creator_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='账单记录（消费/游戏）';


-- 5. 记录参与人表（含收/支方向与金额）
CREATE TABLE IF NOT EXISTS `record_participants` (
    `id`         INT            NOT NULL AUTO_INCREMENT,
    `record_id`  INT            NOT NULL COMMENT '记录 ID',
    `user_id`    INT            NOT NULL COMMENT '用户 ID',
    `amount`     DECIMAL(10, 2) NOT NULL COMMENT '金额（正数）',
    `status`     VARCHAR(16)    NOT NULL COMMENT '收/支: income / expense',
    `created_at` DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_record_user` (`record_id`, `user_id`),
    KEY `idx_user` (`user_id`),
    CONSTRAINT `fk_participants_record` FOREIGN KEY (`record_id`) REFERENCES `bill_records` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_participants_user`   FOREIGN KEY (`user_id`)   REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='记录参与人（收/支方向）';
