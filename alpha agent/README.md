# Alpha Cognitive System

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Version](https://img.shields.io/badge/version-3.0-orange.svg)

Alpha Cognitive System is an AI-powered Chinese language understanding system designed to simulate human-like language learning and comprehension. It features dynamic learning capabilities, syntactic parsing, and semantic role labeling to understand natural language input.

## 🌟 Features

### Core Capabilities
- **Intent Recognition**: Understands user's natural language input and identifies their intentions
- **Word Building**: Generates Chinese words from given characters
- **Sentence Building**: Creates meaningful sentences using provided words
- **Reading Comprehension**: Analyzes text and calculates comprehension rate
- **Word Explanation**: Explains the meaning and usage of Chinese words
- **Sentence Parsing**: Deep semantic analysis with role labeling

### Advanced Features
- **Part-of-Speech (POS) Recognition**: Identifies nouns, verbs, adjectives, adverbs, pronouns, and more
- **Dynamic Learning**: Automatically detects unknown words and adds them to learning queue
- **Semantic Role Labeling**: Extracts subject, action, object, attribute roles from sentences
- **Knowledge Persistence**: Saves learned knowledge to JSON files for persistence
- **Object Attribute Graph**: Multi-dimensional attribute mapping for concept understanding

## 🏗️ Architecture

```
Alpha Cognitive System
├── core/                 # Core engine and dispatcher
│   ├── alpha_engine.py   # Main cognitive engine
│   ├── skill_dispatcher.py  # Intent-based skill router
│   ├── intent_recognizer.py # Intent recognition engine
│   ├── memory_manager.py    # Short/long-term memory management
│   └── object_model.py      # Object-oriented knowledge model
│
├── skills/               # Cognitive skills modules
│   ├── sentence_parser.py   # Sentence semantic parsing (POS + dynamic learning)
│   ├── dynamic_word_builder.py # Word composition
│   ├── sentence_builder.py     # Sentence generation
│   ├── reading_skill.py        # Text comprehension
│   └── word_explainer.py       # Word explanation
│
├── knowledge/            # Knowledge base and loader
│   ├── knowledge_base.json     # Core vocabulary with POS tags
│   ├── knowledge_loader.py     # Knowledge loading and management
│   ├── object_attributes.py    # Object attribute graph
│   └── long_term_memory.json   # Long-term memory storage
│
├── tools/                # Utility tools
│   └── hanzi_parser.py         # Chinese character analysis
│
├── extensions/           # Extension scripts
│   └── generate_knowledge_base.py # Knowledge base generation
│
└── main.py               # Interactive entry point
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- No external dependencies required (pure Python implementation)

### Installation



### Running the System

```bash
python main.py
```

### Example Interaction

```
============================================
🤖 Alpha Cognitive System V3.0 Interactive Mode Started!
============================================

📚 Knowledge Base Loaded:
   - Common Words: 1093
   - Common Characters: 3500
   - Communication Chunks: 45
   - Semantic Categories: 20
   - Collocation Rules: 15

💡 You can say:
  - Greetings: 'Hello', 'Hi'
  - Word Building: 'Make words with '明'', 'How to form words with this character'
  - Sentence Building: 'Make a sentence with '喜欢'', 'Write a sentence'
  - Reading: 'Read: I like the bright sun', 'Analyze this text'
  - Explanation: 'Explain what '幸福' means', 'What is artificial intelligence'
  - Sentence Parsing: 'Parse sentence: You are a good person', 'Understand this sentence'

Enter 'exit' or 'quit' to exit the system.
--------------------------------------------

You: Hello
🌟 Alpha: Hello, I'm Alpha!

You: Parse sentence: Alpha now truly has sentence semantic parsing capability
🌟 Alpha: Sentence semantic parsing completed
    Sentence Type: Action Sentence (SVO)
    Semantic Roles: Subject=Alpha, Action=possesses, Object=sentence semantic parsing capability
    Explanation: This sentence describes an action: 'Alpha' is 'possessing' 'sentence semantic parsing capability'. 'Possesses' is an action verb.
```

## 📖 Usage Examples

### Word Building
```
You: Make words with '明'
🌟 Alpha: Successfully generated 3 words for '明'
    明天、光明、明亮
```

### Sentence Parsing
```
You: Parse sentence: I like learning new knowledge
🌟 Alpha: Sentence semantic parsing completed
    Sentence Type: Action Sentence (SVO)
    Semantic Roles: Subject=Speaker, Action=likes, Object=knowledge
```

### Dynamic Learning
```
You: Parse sentence: Alpha is learning programming algorithms
🌟 Alpha: Sentence semantic parsing completed
    📝 Learning Tip: Found unrecognized words: 编程, 算法
       Added to [Learning Queue], use learn_new_word(word, pos) to teach me.

You: (Teach Alpha: '编程' is a verb, '算法' is a noun)
You: Parse sentence: Alpha is learning programming algorithms
🌟 Alpha: Sentence semantic parsing completed
    Sentence Type: Action Sentence (SVO)
    Semantic Roles: Subject=Alpha, Action=learning, Object=algorithms
```

## 🔧 API Usage

### Programmatic Access

```python
from knowledge.knowledge_loader import KnowledgeLoader
from skills.sentence_parser import SentenceParserSkill

# Initialize knowledge loader and parser
loader = KnowledgeLoader()
parser = SentenceParserSkill(loader)

# Parse a sentence
result = parser.execute("Alpha now truly has sentence semantic parsing capability")

if result['success']:
    parsed = result['result']
    print(f"Sentence Type: {parsed['sentence_type']}")
    print(f"Semantic Roles: {parsed['semantic_roles']}")
    print(f"Explanation: {parsed['explanation']}")

# Teach new words
parser.learn_new_word("algorithm", "n")
parser.learn_new_word("program", "v")

# Save knowledge to file
loader.save_knowledge()
```

### Available Methods

| Method | Description |
|--------|-------------|
| `parser.execute(sentence)` | Parse a sentence and extract semantic roles |
| `parser.learn_new_word(word, pos)` | Teach Alpha a new word with part-of-speech |
| `parser.get_learning_queue()` | Get the queue of unrecognized words |
| `loader.save_knowledge()` | Persist all learned knowledge |
| `loader.get_learning_statistics()` | Get learning statistics |

## 📊 Knowledge Structure

### Part-of-Speech Tags
- **n**: Noun (阿尔法、句子、能力)
- **v**: Verb (具备、学习、提升)
- **adj**: Adjective (真正、好、红)
- **adv**: Adverb (现在、已经、正在)
- **pron**: Pronoun (我、你、他)
- **copula**: Copula verb (是、为、叫做)
- **aux**: Auxiliary (的、了、过)

### Semantic Roles
- **Subject**: The entity performing the action
- **Action**: The core verb
- **Object**: The entity receiving the action
- **Attribute**: The property being described
- **Copula**: The linking verb

## 🧠 Learning Mechanism

Alpha's learning system simulates how human students acquire language:

1. **Initial Stage**: Recognizes only predefined words and patterns
2. **Discovery**: Encounters unknown words during parsing
3. **Recording**: Adds unknown words to learning queue with context
4. **Teaching**: External instruction via `learn_new_word()`
5. **Integration**: New words become part of the knowledge base
6. **Retention**: Knowledge persisted to JSON for future sessions

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Inspired by cognitive science and language acquisition theories
- Built with pure Python for maximum compatibility
- Designed for educational purposes and AI research

---

**Alpha Cognitive System** - Learning to understand Chinese, one sentence at a time.
