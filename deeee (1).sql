-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1:3306
-- Generation Time: May 26, 2025 at 04:01 AM
-- Server version: 9.1.0
-- PHP Version: 8.3.14

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `deeee`
--

-- --------------------------------------------------------

--
-- Table structure for table `alembic_version`
--

DROP TABLE IF EXISTS `alembic_version`;
CREATE TABLE IF NOT EXISTS `alembic_version` (
  `version_num` varchar(32) COLLATE utf8mb4_general_ci NOT NULL,
  PRIMARY KEY (`version_num`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `alembic_version`
--

INSERT INTO `alembic_version` (`version_num`) VALUES
('4a1a3a9f4cb5');

-- --------------------------------------------------------

--
-- Table structure for table `chat`
--

DROP TABLE IF EXISTS `chat`;
CREATE TABLE IF NOT EXISTS `chat` (
  `id` int NOT NULL AUTO_INCREMENT,
  `sender_id` int NOT NULL,
  `recipient_id` int NOT NULL,
  `body` text CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `created_at` datetime DEFAULT NULL,
  `is_read` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `recipient_id` (`recipient_id`),
  KEY `sender_id` (`sender_id`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `chat`
--

INSERT INTO `chat` (`id`, `sender_id`, `recipient_id`, `body`, `created_at`, `is_read`) VALUES
(11, 16, 1, 'gggggggggggggggg\n', '2025-05-25 20:56:11', 1),
(12, 1, 16, 'sdfsdfsdfsdf', '2025-05-25 20:59:16', 1),
(13, 1, 18, 'sdfsafshddfjfgjgj', '2025-05-25 20:59:25', 0),
(14, 16, 1, 'jjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjj', '2025-05-26 03:56:59', 0);

-- --------------------------------------------------------

--
-- Table structure for table `disease`
--

DROP TABLE IF EXISTS `disease`;
CREATE TABLE IF NOT EXISTS `disease` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) COLLATE utf8mb4_general_ci NOT NULL,
  `description` text COLLATE utf8mb4_general_ci,
  `is_ai_predicted` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `disease`
--

INSERT INTO `disease` (`id`, `name`, `description`, `is_ai_predicted`) VALUES
(1, 'Test Disease', 'This is a test disease for the chat system.', NULL),
(2, 'Rheumatoid Arthritis', 'AI Predicted Disease', NULL),
(3, 'COVID-19', 'AI Predicted Disease', NULL),
(4, 'Cervical spondylosis', 'AI Predicted Disease', 1),
(5, 'Psoriasis', 'AI Predicted Disease', 1),
(6, 'Peptic ulcer diseae', 'AI Predicted Disease', 1),
(7, 'Paralysis (brain hemorrhage)', 'AI Predicted Disease', 1),
(8, 'Gastroenteritis', 'AI Predicted Disease', 1),
(9, 'Chronic cholestasis', 'AI Predicted Disease', 1),
(10, 'Arthritis', 'AI Predicted Disease', 1);

-- --------------------------------------------------------

--
-- Table structure for table `medicine`
--

DROP TABLE IF EXISTS `medicine`;
CREATE TABLE IF NOT EXISTS `medicine` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) COLLATE utf8mb4_general_ci NOT NULL,
  `description` text COLLATE utf8mb4_general_ci,
  `dosage` varchar(100) COLLATE utf8mb4_general_ci DEFAULT NULL,
  `disease_id` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `disease_id` (`disease_id`)
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `medicine`
--

INSERT INTO `medicine` (`id`, `name`, `description`, `dosage`, `disease_id`) VALUES
(1, 'Ursodeoxycholic acid', 'AI Recommended Medicine', 'Consult a doctor for proper dosage', 9),
(2, 'Cholestyramine', 'AI Recommended Medicine', 'Consult a doctor for proper dosage', 9),
(3, 'Methotrexate', 'AI Recommended Medicine', 'Consult a doctor for proper dosage', 9),
(4, 'Corticosteroids', 'AI Recommended Medicine', 'Consult a doctor for proper dosage', 9),
(5, 'Liver transplant', 'AI Recommended Medicine', 'Consult a doctor for proper dosage', 9),
(6, 'Topical treatments', 'AI Recommended Medicine', 'Consult a doctor for proper dosage', 5),
(7, 'Phototherapy', 'AI Recommended Medicine', 'Consult a doctor for proper dosage', 5),
(8, 'Systemic medications', 'AI Recommended Medicine', 'Consult a doctor for proper dosage', 5),
(9, 'Biologics', 'AI Recommended Medicine', 'Consult a doctor for proper dosage', 5),
(10, 'Coal tar', 'AI Recommended Medicine', 'Consult a doctor for proper dosage', 5),
(11, 'Pain relievers', 'AI Recommended Medicine', 'Consult a doctor for proper dosage', 4),
(12, 'Muscle relaxants', 'AI Recommended Medicine', 'Consult a doctor for proper dosage', 4),
(13, 'Physical therapy', 'AI Recommended Medicine', 'Consult a doctor for proper dosage', 4),
(14, 'Neck braces', 'AI Recommended Medicine', 'Consult a doctor for proper dosage', 4),
(15, 'Corticosteroids', 'AI Recommended Medicine', 'Consult a doctor for proper dosage', 4);

-- --------------------------------------------------------

--
-- Table structure for table `message`
--

DROP TABLE IF EXISTS `message`;
CREATE TABLE IF NOT EXISTS `message` (
  `id` int NOT NULL AUTO_INCREMENT,
  `sender_id` int NOT NULL,
  `recipient_id` int NOT NULL,
  `prediction_id` int NOT NULL,
  `body` text COLLATE utf8mb4_general_ci NOT NULL,
  `created_at` datetime DEFAULT NULL,
  `is_read` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `prediction_id` (`prediction_id`),
  KEY `recipient_id` (`recipient_id`),
  KEY `sender_id` (`sender_id`)
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `message`
--

INSERT INTO `message` (`id`, `sender_id`, `recipient_id`, `prediction_id`, `body`, `created_at`, `is_read`) VALUES
(5, 1, 16, 7, 'hi from the patient', '2025-05-17 11:56:01', 1),
(9, 17, 18, 25, 'hi don', '2025-05-18 17:48:15', 1),
(10, 17, 18, 26, 'hi', '2025-05-19 17:54:08', 1);

-- --------------------------------------------------------

--
-- Table structure for table `prediction`
--

DROP TABLE IF EXISTS `prediction`;
CREATE TABLE IF NOT EXISTS `prediction` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `disease_id` int NOT NULL,
  `symptoms` text COLLATE utf8mb4_general_ci NOT NULL,
  `confidence` float NOT NULL,
  `created_at` datetime DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL,
  `is_reviewed` tinyint(1) DEFAULT NULL,
  `is_approved` tinyint(1) DEFAULT NULL,
  `needs_attention` tinyint(1) DEFAULT NULL,
  `expert_notes` text COLLATE utf8mb4_general_ci,
  `reviewed_by` int DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `disease_id` (`disease_id`),
  KEY `user_id` (`user_id`),
  KEY `reviewed_by` (`reviewed_by`)
) ENGINE=InnoDB AUTO_INCREMENT=28 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `prediction`
--

INSERT INTO `prediction` (`id`, `user_id`, `disease_id`, `symptoms`, `confidence`, `created_at`, `updated_at`, `is_reviewed`, `is_approved`, `needs_attention`, `expert_notes`, `reviewed_by`) VALUES
(7, 1, 4, 'neck_pain,irritation_in_anus,pus_filled_pimples,nausea', 95.0207, '2025-05-17 11:55:32', '2025-05-26 03:56:23', 1, 1, 0, 'gggggggggggg', 16),
(22, 1, 9, 'blackheads,irritation_in_anus,movement_stiffness,cramps,pus_filled_pimples', 20.2322, '2025-05-18 11:00:49', '2025-05-26 03:56:36', 1, 1, 1, 'hhhhhhhhhhhh', 16),
(23, 1, 9, 'blackheads,irritation_in_anus,movement_stiffness,cramps,pus_filled_pimples,indigestion', 20.2322, '2025-05-18 17:24:05', '2025-05-26 03:56:05', 1, 1, 0, 'jjjj', 16),
(24, 17, 9, 'blackheads,irritation_in_anus,movement_stiffness,cramps,pus_filled_pimples,indigestion', 20.2322, '2025-05-18 17:45:06', '2025-05-26 03:56:14', 1, 0, 0, 'kkkkkkkkkkkkk', 16),
(25, 17, 4, 'foul_smell_of_urine,neck_pain,blackheads,irritation_in_anus,movement_stiffness', 79.4395, '2025-05-18 17:48:04', '2025-05-25 21:31:21', 1, 0, 0, 'gggggggg', 16),
(26, 17, 9, 'irritation_in_anus,movement_stiffness,cramps,pus_filled_pimples,indigestion', 20.2322, '2025-05-19 17:54:01', '2025-05-25 21:24:13', 1, 1, 0, 'ddfdff', 16);

-- --------------------------------------------------------

--
-- Table structure for table `prediction_medicine`
--

DROP TABLE IF EXISTS `prediction_medicine`;
CREATE TABLE IF NOT EXISTS `prediction_medicine` (
  `id` int NOT NULL AUTO_INCREMENT,
  `prediction_id` int NOT NULL,
  `medicine_id` int NOT NULL,
  `is_recommended` tinyint(1) DEFAULT '1',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `prediction_id` (`prediction_id`),
  KEY `medicine_id` (`medicine_id`)
) ENGINE=InnoDB AUTO_INCREMENT=232 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `prediction_medicine`
--

INSERT INTO `prediction_medicine` (`id`, `prediction_id`, `medicine_id`, `is_recommended`, `created_at`) VALUES
(1, 7, 11, 1, '2025-05-17 11:55:32'),
(2, 7, 12, 1, '2025-05-17 11:55:32'),
(3, 7, 13, 1, '2025-05-17 11:55:32'),
(4, 7, 14, 1, '2025-05-17 11:55:32'),
(5, 7, 15, 1, '2025-05-17 11:55:32'),
(156, 54, 26, 1, '2025-05-22 06:54:33'),
(157, 54, 27, 1, '2025-05-22 06:54:33'),
(158, 54, 28, 1, '2025-05-22 06:54:33'),
(159, 54, 29, 1, '2025-05-22 06:54:33'),
(160, 54, 30, 1, '2025-05-22 06:54:33'),
(161, 55, 1, 1, '2025-05-22 06:57:35'),
(162, 55, 2, 1, '2025-05-22 06:57:35'),
(163, 55, 3, 1, '2025-05-22 06:57:35'),
(164, 55, 4, 1, '2025-05-22 06:57:35'),
(165, 55, 5, 1, '2025-05-22 06:57:35'),
(166, 56, 1, 1, '2025-05-22 07:01:38'),
(167, 56, 2, 1, '2025-05-22 07:01:38'),
(168, 56, 3, 1, '2025-05-22 07:01:38'),
(169, 56, 4, 1, '2025-05-22 07:01:38'),
(170, 56, 5, 1, '2025-05-22 07:01:38'),
(171, 57, 1, 1, '2025-05-22 07:03:35'),
(172, 57, 2, 1, '2025-05-22 07:03:35'),
(173, 57, 3, 1, '2025-05-22 07:03:35'),
(174, 57, 4, 1, '2025-05-22 07:03:35'),
(175, 57, 5, 1, '2025-05-22 07:03:35'),
(176, 58, 31, 1, '2025-05-22 07:04:39'),
(177, 59, 26, 1, '2025-05-24 15:05:18'),
(178, 59, 27, 1, '2025-05-24 15:05:18'),
(179, 59, 28, 1, '2025-05-24 15:05:18'),
(180, 59, 29, 1, '2025-05-24 15:05:18'),
(181, 59, 30, 1, '2025-05-24 15:05:18'),
(182, 60, 1, 1, '2025-05-24 15:18:44'),
(183, 60, 2, 1, '2025-05-24 15:18:44'),
(184, 60, 3, 1, '2025-05-24 15:18:44'),
(185, 60, 4, 1, '2025-05-24 15:18:44'),
(186, 60, 5, 1, '2025-05-24 15:18:44'),
(187, 61, 11, 1, '2025-05-24 19:25:52'),
(188, 61, 12, 1, '2025-05-24 19:25:52'),
(189, 61, 13, 1, '2025-05-24 19:25:52'),
(190, 61, 14, 1, '2025-05-24 19:25:52'),
(191, 61, 15, 1, '2025-05-24 19:25:52'),
(192, 62, 11, 1, '2025-05-24 19:29:16'),
(193, 62, 12, 1, '2025-05-24 19:29:16'),
(194, 62, 13, 1, '2025-05-24 19:29:16'),
(195, 62, 14, 1, '2025-05-24 19:29:16'),
(196, 62, 15, 1, '2025-05-24 19:29:16'),
(202, 65, 11, 1, '2025-05-25 17:09:44'),
(203, 65, 12, 1, '2025-05-25 17:09:44'),
(204, 65, 13, 1, '2025-05-25 17:09:44'),
(205, 65, 14, 1, '2025-05-25 17:09:44'),
(206, 65, 15, 1, '2025-05-25 17:09:44'),
(207, 66, 11, 1, '2025-05-25 17:14:15'),
(208, 66, 12, 1, '2025-05-25 17:14:15'),
(209, 66, 13, 1, '2025-05-25 17:14:15'),
(210, 66, 14, 1, '2025-05-25 17:14:15'),
(211, 66, 15, 1, '2025-05-25 17:14:15'),
(212, 67, 11, 1, '2025-05-25 17:18:55'),
(213, 67, 12, 1, '2025-05-25 17:18:55'),
(214, 67, 13, 1, '2025-05-25 17:18:55'),
(215, 67, 14, 1, '2025-05-25 17:18:55'),
(216, 67, 15, 1, '2025-05-25 17:18:55'),
(217, 68, 11, 1, '2025-05-25 18:06:02'),
(218, 68, 12, 1, '2025-05-25 18:06:02'),
(219, 68, 13, 1, '2025-05-25 18:06:02'),
(220, 68, 14, 1, '2025-05-25 18:06:02'),
(221, 68, 15, 1, '2025-05-25 18:06:02'),
(222, 69, 11, 1, '2025-05-25 18:27:48'),
(223, 69, 12, 1, '2025-05-25 18:27:48'),
(224, 69, 13, 1, '2025-05-25 18:27:48'),
(225, 69, 14, 1, '2025-05-25 18:27:48'),
(226, 69, 15, 1, '2025-05-25 18:27:48');

-- --------------------------------------------------------

--
-- Table structure for table `user`
--

DROP TABLE IF EXISTS `user`;
CREATE TABLE IF NOT EXISTS `user` (
  `id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(64) COLLATE utf8mb4_general_ci DEFAULT NULL,
  `email` varchar(120) COLLATE utf8mb4_general_ci NOT NULL,
  `password_hash` varchar(256) COLLATE utf8mb4_general_ci DEFAULT NULL,
  `role` varchar(20) COLLATE utf8mb4_general_ci NOT NULL,
  `created_at` datetime DEFAULT NULL,
  `full_name` varchar(100) COLLATE utf8mb4_general_ci DEFAULT NULL,
  `specialization` varchar(100) COLLATE utf8mb4_general_ci DEFAULT NULL,
  `license_number` varchar(50) COLLATE utf8mb4_general_ci DEFAULT NULL,
  `is_approved` tinyint(1) DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `email` (`email`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=22 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `user`
--

INSERT INTO `user` (`id`, `username`, `email`, `password_hash`, `role`, `created_at`, `full_name`, `specialization`, `license_number`, `is_approved`, `updated_at`) VALUES
(1, 'admin', 'admin@example.com', 'pbkdf2:sha256:600000$pCcKrL9o4iAN7fQY$ae14269b17f7434bad20506db1eecc7675abdca8976afd2ebc8a7b29b095c0d9', 'admin', NULL, 'Admin', NULL, NULL, NULL, '2025-05-18 17:23:54'),
(16, NULL, 'expert@gmail.com', 'pbkdf2:sha256:1000000$Ck72gvHdHYJejkOz$b369dc39c862b8543046f6db899d8c58f52d35138a217e16a6d4d0279207822f', 'medical_expert', '2025-04-12 19:56:33', 'Medical Expert', 'Medical Doctor', 'B-22865', 1, NULL),
(17, NULL, 'hafiz@gmail.com', 'pbkdf2:sha256:260000$2rHWGLQCj6eUUHo1$3e0255e9d4fb9f271f86fd7b06c6cac7ca529dd2fc8a43630476c401828d741f', 'patient', '2025-05-18 17:44:56', 'Hafizo', NULL, NULL, 0, '2025-05-19 17:53:44'),
(18, NULL, 'surgeon@example.com', 'pbkdf2:sha256:260000$o6GAUF8WPvMsFT58$5dac507807316616f51cbf4368535203698615084fdf6ca15b4df07520f11a53', 'medical_expert', '2025-05-18 17:46:41', 'Surgeon', 'Surgeon', '3836ddd', 1, '2025-05-18 17:46:41'),
(20, NULL, 'kasim@example.com', 'pbkdf2:sha256:1000000$hNfbwk35IEK3otTl$6ac60b27da8522ee3b05aeb926bbc07b5e950498f22f935aae5db30dc06c93c8', 'medical_expert', '2025-05-26 03:58:17', 'kasim kedir', 'Medical expert', 'MDX1234', 1, '2025-05-26 03:58:17'),
(21, NULL, 'murad@gmail.com', 'pbkdf2:sha256:1000000$MTRIi2ZB3bgnNESt$b185219e59dd338266e256baad7ea689adef3ba1ff8e0ef4568c6b0bca609d95', 'medical_expert', '2025-05-26 03:59:27', 'murad abayneh', 'Medical expert', 'MDX1235', 1, '2025-05-26 03:59:27');

--
-- Constraints for dumped tables
--

--
-- Constraints for table `chat`
--
-- ALTER TABLE `chat`
--   ADD CONSTRAINT `chat_ibfk_1` FOREIGN KEY (`recipient_id`) REFERENCES `user` (`id`) ON DELETE CASCADE,
--   ADD CONSTRAINT `chat_ibfk_2` FOREIGN KEY (`sender_id`) REFERENCES `user` (`id`) ON DELETE CASCADE;

-- --
-- -- Constraints for table `medicine`
-- --
-- ALTER TABLE `medicine`
--   ADD CONSTRAINT `medicine_ibfk_1` FOREIGN KEY (`disease_id`) REFERENCES `disease` (`id`);

-- --
-- -- Constraints for table `message`
-- --
-- ALTER TABLE `message`
--   ADD CONSTRAINT `message_ibfk_1` FOREIGN KEY (`prediction_id`) REFERENCES `prediction` (`id`),
--   ADD CONSTRAINT `message_ibfk_2` FOREIGN KEY (`recipient_id`) REFERENCES `user` (`id`),
--   ADD CONSTRAINT `message_ibfk_3` FOREIGN KEY (`sender_id`) REFERENCES `user` (`id`);

-- --
-- -- Constraints for table `prediction`
-- --
-- ALTER TABLE `prediction`
--   ADD CONSTRAINT `prediction_ibfk_1` FOREIGN KEY (`disease_id`) REFERENCES `disease` (`id`),
--   ADD CONSTRAINT `prediction_ibfk_2` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`),
--   ADD CONSTRAINT `prediction_ibfk_3` FOREIGN KEY (`reviewed_by`) REFERENCES `user` (`id`);

-- For 'chat' table:
ALTER TABLE `chat`
DROP FOREIGN KEY `chat_ibfk_1`,
DROP FOREIGN KEY `chat_ibfk_2`;

ALTER TABLE `chat`
ADD CONSTRAINT `chat_ibfk_1` FOREIGN KEY (`recipient_id`) REFERENCES `user` (`id`) ON DELETE CASCADE,
ADD CONSTRAINT `chat_ibfk_2` FOREIGN KEY (`sender_id`) REFERENCES `user` (`id`) ON DELETE CASCADE;

-- For 'message' table:
ALTER TABLE `message`
DROP FOREIGN KEY `message_ibfk_2`,
DROP FOREIGN KEY `message_ibfk_3`;

ALTER TABLE `message`
ADD CONSTRAINT `message_ibfk_2` FOREIGN KEY (`recipient_id`) REFERENCES `user` (`id`) ON DELETE CASCADE,
ADD CONSTRAINT `message_ibfk_3` FOREIGN KEY (`sender_id`) REFERENCES `user` (`id`) ON DELETE CASCADE;

-- For 'prediction' table:
ALTER TABLE `prediction`
DROP FOREIGN KEY `prediction_ibfk_2`, -- user_id
DROP FOREIGN KEY `prediction_ibfk_3`; -- reviewed_by

ALTER TABLE `prediction`
ADD CONSTRAINT `prediction_ibfk_2` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE,
ADD CONSTRAINT `prediction_ibfk_3` FOREIGN KEY (`reviewed_by`) REFERENCES `user` (`id`) ON DELETE SET NULL; -- Note: SET NULL here

COMMIT;

-- /*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
-- /*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
-- /*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
