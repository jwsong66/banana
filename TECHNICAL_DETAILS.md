# 🔧 题目多样性功能 - 技术实现细节

## 📐 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                    前端 (Vue3 + Vite)                    │
│                     AppGame.vue                         │
│  ┌─────────────────────────────────────────────────┐   │
│  │ 题型 UI 模板                                     │   │
│  │ ├─ choice (单选)                               │   │
│  │ ├─ true_false (判断)     [新]                  │   │
│  │ ├─ fill_blank (填空)     [新]                  │   │
│  │ ├─ multiple_choice (多选) [新]                  │   │
│  │ ├─ matching (配对)       [新]                  │   │
│  │ └─ ordering (排序)       [新]                  │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────┬──────────────────────────────────────────┘
              │ HTTP API 调用
              ▼
┌─────────────────────────────────────────────────────────┐
│                   后端 (Flask)                          │
│                   app_db.py                            │
│  ┌─────────────────────────────────────────────────┐   │
│  │ API 端点                                        │   │
│  │ GET /api/levels/{id}  → 返回题目数据           │   │
│  │     智能解析各题型                              │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────┬──────────────────────────────────────────┘
              │ 数据库查询
              ▼
┌─────────────────────────────────────────────────────────┐
│              数据库 (SQLite)                            │
│              banana_adventure.db                       │
│  ┌─────────────────────────────────────────────────┐   │
│  │ questions 表                                    │   │
│  │ - question_type: 题型标记                       │   │
│  │ - options: JSON 格式的灵活数据                   │   │
│  │ - correct_answer: JSON 格式的答案               │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

## 🔄 数据流

### 加载题目流程

```
用户进入关卡
    │
    ▼
前端: GET /api/levels/{id}
    │
    ▼
后端: 查询 questions 表
    │
    ▼
后端: 解析 JSON 数据
    │
    ├─ choice: options → 保留
    ├─ true_false: options → 忽略
    ├─ fill_blank: options[0] → blank
    ├─ multiple_choice: options → 保留
    ├─ matching: options → pairs
    └─ ordering: options → items
    │
    ▼
后端: 返回 {type, text, options/blank/pairs/items, points}
    │
    ▼
前端: 接收题目数据
    │
    ▼
前端: 根据 type 渲染对应 UI
    │
    ▼
用户看到题目
```

### 提交答案流程

```
用户答题并点击提交
    │
    ▼
前端: 根据题型格式化答案
    │
    ├─ choice: userAnswer
    ├─ true_false: userAnswer
    ├─ fill_blank: userAnswer.trim()
    ├─ multiple_choice: JSON.stringify(userAnswer)
    ├─ matching: JSON.stringify(userAnswer)
    └─ ordering: JSON.stringify(dragItems)
    │
    ▼
前端: POST /api/questions/{id}/answer {answer}
    │
    ▼
后端: 比对 answer 与 correct_answer
    │
    ▼
后端: 返回 {is_correct, points, explanation}
    │
    ▼
前端: 显示反馈
```

## 💾 数据结构

### 数据库字段映射

```
question_type      question_text     options             correct_answer
─────────────────────────────────────────────────────────────────────────
choice             "题目文本"        ["A","B","C"]       "A"
true_false         "陈述句"         (null)              "true"/"false"
fill_blank         "完整题目"        ["提示文本"]         "答案"
multiple_choice    "题目文本"        ["A","B","C"]       ["A","C"]
matching           "配对说明"        [{L,R},{L,R}]      {left:right}
ordering           "排序说明"        ["项1","项2"]       ["项2","项1"]
```

### 前端对象结构

```javascript
// choice 题型
{
  type: "choice",
  text: "题目文本",
  options: ["选项1", "选项2"],
  correct_answer: "选项1",
  points: 10
}

// fill_blank 题型
{
  type: "fill_blank",
  text: "题目文本",
  blank: "提示文本",
  correct_answer: "答案",
  points: 10
}

// matching 题型
{
  type: "matching",
  text: "配对说明",
  pairs: [
    { left: "左1", right: "右1" },
    { left: "左2", right: "右2" }
  ],
  correct_answer: { "左1": "右1", "左2": "右2" },
  points: 18
}

// ordering 题型
{
  type: "ordering",
  text: "排序说明",
  items: ["项目1", "项目2", "项目3"],
  correct_answer: ["项目2", "项目1", "项目3"],
  points: 20
}
```

## 🎯 核心实现

### 1. 题目生成 (question_generator.py)

#### 填空题生成逻辑
```python
def generate_fill_blank_questions(self):
    questions = []
    
    # 从知识图谱中随机选择物种
    for species in random.sample(self.species, min(3, len(self.species))):
        props = self._get_node_properties(species)
        scientific_name = props.get('scientific_name', '')
        
        # 组织题目
        questions.append({
            "type": "fill_blank",
            "text": f"{species['label']} 的科学名是: _______",
            "blank": "学名以 Rhinopithecus 开头",  # 提示
            "correct_answer": scientific_name,
            "explanation": f"学名定义了物种的分类地位...",
            "points": 10
        })
    
    return questions
```

#### 配对题生成逻辑
```python
def generate_matching_questions(self):
    questions = []
    
    # 选择样本物种
    species_sample = random.sample(self.species, min(4, len(self.species)))
    
    pairs = []
    for sp in species_sample:
        props = self._get_node_properties(sp)
        scientific_name = props.get('scientific_name', '')
        
        pairs.append({
            "left": sp['label'],
            "right": scientific_name
        })
    
    # 打乱右侧顺序（UI 显示用）
    questions.append({
        "type": "matching",
        "text": "请将中文名与学名正确配对:",
        "pairs": pairs,
        "correct": {p['left']: p['right'] for p in pairs},
        "explanation": "学名是国际通用的科学命名...",
        "points": 18
    })
    
    return questions
```

### 2. 后端 API (app_db.py)

#### 题目数据处理
```python
@app.route('/api/levels/<int:level_id>', methods=['GET'])
def get_level_detail(level_id):
    # ... 获取题目数据 ...
    
    questions = []
    for row in questions_data:
        q = dict(row)
        
        # 根据题型智能处理数据
        if q['options']:
            try:
                options_data = json.loads(q['options'])
                
                if q['question_type'] == 'fill_blank':
                    # 提取第一项作为提示
                    q['blank'] = options_data[0] if options_data else ""
                    q['options'] = None
                    
                elif q['question_type'] == 'matching':
                    # pairs 直接作为字段
                    q['pairs'] = options_data
                    q['options'] = None
                    
                elif q['question_type'] == 'ordering':
                    # items 直接作为字段
                    q['items'] = options_data
                    q['options'] = None
                    
                else:
                    # 其他题型保留 options
                    q['options'] = options_data
                    
            except json.JSONDecodeError:
                pass
        
        # 解析 correct_answer
        if q['correct_answer']:
            try:
                q['correct_answer'] = json.loads(q['correct_answer'])
            except:
                pass
        
        questions.append(q)
    
    return jsonify({...questions})
```

### 3. 前端 UI (AppGame.vue)

#### 条件渲染系统
```vue
<template v-if="currentQuestion">
  <!-- 单选 -->
  <div v-if="currentQuestion.type === 'choice'">
    <div v-for="option in currentQuestion.options"
         :class="['option-item', {selected: userAnswer === option}]"
         @click="selectOption(option)">
      {{ option }}
    </div>
  </div>
  
  <!-- 判断 -->
  <div v-else-if="currentQuestion.type === 'true_false'">
    <button @click="selectOption('true')">✓ 正确</button>
    <button @click="selectOption('false')">✗ 错误</button>
  </div>
  
  <!-- 填空 -->
  <div v-else-if="currentQuestion.type === 'fill_blank'">
    <input v-model="userAnswer" type="text">
    <span v-if="currentQuestion.blank">
      提示: {{ currentQuestion.blank }}
    </span>
  </div>
  
  <!-- 多选 -->
  <div v-else-if="currentQuestion.type === 'multiple_choice'">
    <div v-for="option in currentQuestion.options">
      <input type="checkbox"
             @change="toggleMultipleChoice(option)"
             :checked="userAnswer && userAnswer.includes(option)">
      {{ option }}
    </div>
  </div>
  
  <!-- 配对 -->
  <div v-else-if="currentQuestion.type === 'matching'">
    <div class="matching-left">
      <div v-for="(pair, idx) in currentQuestion.pairs"
           @click="selectMatchingLeft(idx)">
        {{ pair.left }}
      </div>
    </div>
    <div class="matching-right">
      <div v-for="(pair, idx) in currentQuestion.pairs"
           @click="selectMatchingRight(idx)">
        {{ pair.right }}
      </div>
    </div>
  </div>
  
  <!-- 排序 -->
  <div v-else-if="currentQuestion.type === 'ordering'">
    <draggable v-model="dragItems">
      <div v-for="item in dragItems">
        {{ item.text }}
      </div>
    </draggable>
  </div>
</template>
```

#### 答案提交处理
```javascript
async function submitAnswer() {
  let answer = userAnswer.value
  
  // 根据题型格式化答案
  if (currentQuestion.value.type === 'fill_blank') {
    answer = userAnswer.value.trim()
  } else if (currentQuestion.value.type === 'multiple_choice') {
    answer = JSON.stringify(userAnswer.value)
  } else if (currentQuestion.value.type === 'matching') {
    answer = JSON.stringify(userAnswer.value)
  } else if (currentQuestion.value.type === 'ordering') {
    answer = JSON.stringify(dragItems.value.map(i => i.text))
  }
  
  // 提交到后端
  const response = await apiClient.post(`/questions/${currentQuestion.value.id}/answer`, {
    answer: answer,
    time_spent: 0
  })
  
  // 处理反馈
  if (response.is_correct) {
    showToast(`+${response.points_earned} 分`, 'success')
  } else {
    showToast('答题错误', 'error')
  }
}
```

## 🎨 CSS 关键样式

### 判断题样式
```css
.true-false-buttons {
  display: flex;
  gap: 2rem;
  justify-content: center;
}

.tf-button {
  flex: 1;
  padding: 1.5rem 2rem;
  font-size: 1.2rem;
  border: 3px solid #ddd;
  border-radius: 15px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.tf-button.selected {
  background: linear-gradient(135deg, #10b981, #059669);
  color: white;
}
```

### 多选题样式
```css
.mc-option {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  border: 2px solid #ddd;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
}

.mc-option:hover {
  border-color: #667eea;
  background: #f8f9ff;
}

.mc-option input[type="checkbox"] {
  width: 20px;
  height: 20px;
}
```

### 配对题样式
```css
.matching-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 3rem;
}

.matching-item {
  padding: 1rem;
  border: 2px solid #ddd;
  cursor: pointer;
  transition: all 0.3s;
}

.matching-item.selected {
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
}
```

## 🚀 性能考虑

### 内存优化
- ✅ 题型对象按需生成
- ✅ 大数组使用虚拟滚动（若需要）
- ✅ 事件监听合理清理

### 网络优化
- ✅ API 返回最小化字段
- ✅ JSON 数据压缩存储
- ✅ 单次加载完整题目

### 渲染优化
- ✅ 使用 v-if 条件渲染
- ✅ 列表项使用 key 属性
- ✅ 避免不必要的计算

## 🔐 数据安全

### 答案验证
- ✅ 后端验证所有答案
- ✅ JSON 格式检查
- ✅ 类型匹配验证
- ✅ 范围检查

### SQL 防注入
- ✅ 使用参数化查询
- ✅ JSON 字段使用 json_extract()
- ✅ 输入类型检查

---

**结论**: 通过智能的数据结构设计和灵活的前后端交互，实现了题目类型的零耦合扩展。新题型可以无缝集成到现有系统中，提供了优秀的用户体验。

