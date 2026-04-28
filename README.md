# 🍽️ 华科食堂菜品智能推荐系统 (HUST Food Recommender)

![Project Status](https://img.shields.io/badge/Status-Completed-success)
![Tech Stack](https://img.shields.io/badge/Tech-HTML%2FJS-blue)
![Algorithm](https://img.shields.io/badge/Algorithm-Conditional_Probability-orange)

## 📌 项目简介

本项目是**数据科学与机器学习**课程“推荐系统冷启动”的落地实现方案。

在推荐系统缺乏大量历史用户数据的“冷启动”阶段，系统面临着如何通过极少量的交互来捕获用户偏好的挑战。本项目通过引入**动态决策树问卷**采集基础小样本数据，并在前端运用**条件概率模型 (Conditional Probability)**，实现了仅通过“2道判断题”即可精准向用户推送食堂30款代表性菜品的智能推荐逻辑。

## ✨ 核心特性

* **📊 纯前端 Excel 数据处理**：集成了 `SheetJS` 库，支持直接在浏览器端解析从“问卷星”导出的 `.xlsx` 原始调研数据，无需后端服务器介入。
* **🧠 条件概率推荐引擎**：算法底层基于条件概率模型。通过提取用户的核心特征（口味偏好 + 主食需求），计算特定特征组合下的菜品历史点击分布，动态生成带有匹配度（%）的推荐结果。
* **🛡️ 鲁棒的“兜底”机制 (Fallback)**：针对冷启动阶段极易出现的数据稀疏或“零频”问题，工程内部预置了基于大盘统计的 `defaultRecs`（默认推荐组），确保系统在任何边缘交互下均能输出合理的推荐项。
* **📈 实时数据可视化**：内置简易控制台，自动追踪计算总样本量、用户画像占比（如重口味主食型）以及热门菜品榜单，并在本地 `localStorage` 实现数据持久化。

## ⚙️ 算法逻辑原理

本系统的推荐逻辑分为“调研”与“映射”两步：

1.  **特征降维**：将复杂的5道饮食偏好调研题，降维提取出区分度最高、正交性最强的两个核心维度：**口味刺激度 (Taste)** 与 **主食依赖度 (Staple)**，将用户划分为四大阵营（如：重口味自由型、清淡主食型）。
2.  **概率映射**：当新用户输入启动问题的答案 (A, B) 时，系统检索历史数据库，通过以下逻辑计算推荐置信度：
    `P(推荐点击 | 特征 A, 特征 B)`
    并结合时间衰减权重（越新的样本权重越高），对候选项进行打分排序，最终输出 Top-6 推荐列表。

## 🚀 快速上手 (How to Run)

本项目采用轻量化的单文件架构（HTML + 内联 CSS/JS），开箱即用，无需配置复杂的开发环境。

1.  **克隆仓库**：
    ```bash
    git clone [https://github.com/your-username/food-recommendation-system.git](https://github.com/your-username/food-recommendation-system.git)
    ```
2.  **运行项目**：
    直接在任意现代浏览器（Chrome, Edge, Safari）中双击打开 `food_recommendation.html` 文件即可运行。
3.  **导入数据**：
    点击页面上的“上传Excel文件”区域，导入从问卷平台导出的原始数据。系统已内置一份 Sample Data 供体验测试。

## 📁 目录结构

```text
├── food_recommendation.html    # 主应用入口（包含UI、逻辑与样式）
├── user_data.json              # 导出的示例统计数据集
└── README.md                   # 项目说明文档
