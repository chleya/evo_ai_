"""
Open Vocabulary - 开放词汇模块

功能:
1. 动态词汇管理
2. 未知词处理
3. 词义学习
4. 词汇扩展
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from collections import defaultdict


class TokenType(Enum):
    """标记类型"""
    KNOWN = "known"           # 已知词
    UNKNOWN = "unknown"       # 未知词
    EMERGING = "emerging"     # 新兴词
    SPECIAL = "special"       # 特殊词


@dataclass
class VocabularyEntry:
    """词汇条目"""
    word: str
    token_type: TokenType
    embedding: Optional[np.ndarray]
    frequency: int
    first_seen: float
    last_seen: float
    meanings: List[str]       # 已知含义


class OpenVocabulary:
    """
    开放词汇处理器
    
    处理开放世界中的词汇:
    1. 动态词汇表
    2. 未知词检测
    3. 词义推断
    4. 持续学习
    """
    
    def __init__(self):
        self.vocabulary: Dict[str, VocabularyEntry] = {}
        self.word_embeddings: Dict[str, np.ndarray] = {}
        self.unknown_words: List[str] = []
        self.word_frequency: Dict[str, int] = defaultdict(int)
        
    def add_word(self, word: str, meaning: str = None,
                embedding: np.ndarray = None) -> VocabularyEntry:
        """
        添加词汇
        
        Args:
            word: 词语
            meaning: 含义
            embedding: 词向量
            
        Returns:
            词汇条目
        """
        if word in self.vocabulary:
            entry = self.vocabulary[word]
            entry.frequency += 1
            entry.last_seen = np.datetime64('now').astype('float64') / 1e9
            if meaning and meaning not in entry.meanings:
                entry.meanings.append(meaning)
            return entry
        
        # 新词汇
        entry = VocabularyEntry(
            word=word,
            token_type=TokenType.EMERGING if self.word_frequency[word] > 0 else TokenType.UNKNOWN,
            embedding=embedding,
            frequency=1,
            first_seen=np.datetime64('now').astype('float64') / 1e9,
            last_seen=np.datetime64('now').astype('float64') / 1e9,
            meanings=[meaning] if meaning else []
        )
        
        self.vocabulary[word] = entry
        self.word_frequency[word] += 1
        
        if embedding is not None:
            self.word_embeddings[word] = embedding
        
        return entry
    
    def tokenize(self, text: str) -> List[Tuple[str, TokenType]]:
        """
        分词
        
        Args:
            text: 输入文本
            
        Returns:
            词列表及类型
        """
        # 简单分词
        words = text.split()
        tokens = []
        
        for word in words:
            word_clean = word.strip('.,!?;:"()[]{}')
            
            if word_clean in self.vocabulary:
                entry = self.vocabulary[word_clean]
                tokens.append((word_clean, entry.token_type))
            else:
                tokens.append((word_clean, TokenType.UNKNOWN))
                if word_clean not in self.unknown_words:
                    self.unknown_words.append(word_clean)
        
        return tokens
    
    def identify_unknown_words(self, tokens: List[str]) -> List[str]:
        """
        识别未知词
        
        Args:
            tokens: 标记列表
            
        Returns:
            未知词列表
        """
        unknown = []
        
        for token in tokens:
            if token not in self.vocabulary:
                unknown.append(token)
                if token not in self.unknown_words:
                    self.unknown_words.append(token)
        
        return unknown
    
    def learn_word_meaning(self, word: str, context: str, 
                          inferred_meaning: str) -> bool:
        """
        学习词义
        
        Args:
            word: 词语
            context: 上下文
            inferred_meaning: 推断的含义
            
        Returns:
            是否成功
        """
        if word not in self.vocabulary:
            self.add_word(word)
        
        entry = self.vocabulary[word]
        
        if inferred_meaning not in entry.meanings:
            entry.meanings.append(inferred_meaning)
        
        # 更新词汇状态
        if entry.token_type == TokenType.UNKNOWN:
            entry.token_type = TokenType.EMERGING
        
        return True
    
    def infer_word_embedding(self, word: str, context_embeddings: List[np.ndarray]) -> np.ndarray:
        """
        推断词向量
        
        Args:
            word: 词语
            context_embeddings: 上下文词向量
            
        Returns:
            推断的词向量
        """
        if context_embeddings:
            # 基于上下文推断
            embedding = np.mean(context_embeddings, axis=0)
        else:
            # 随机初始化
            embedding = np.random.randn(300)
        
        # 归一化
        embedding = embedding / max(np.linalg.norm(embedding), 0.01)
        
        # 如果词汇已存在，更新向量
        if word in self.vocabulary:
            self.vocabulary[word].embedding = embedding
        
        self.word_embeddings[word] = embedding
        
        return embedding
    
    def update_word_frequency(self, word: str) -> None:
        """更新词频"""
        self.word_frequency[word] += 1
        
        if word in self.vocabulary:
            self.vocabulary[word].frequency = self.word_frequency[word]
            self.vocabulary[word].last_seen = np.datetime64('now').astype('float64') / 1e9
    
    def get_vocabulary_statistics(self) -> Dict:
        """获取词汇统计"""
        return {
            'total_words': len(self.vocabulary),
            'known_words': sum(1 for e in self.vocabulary.values() if e.token_type == TokenType.KNOWN),
            'unknown_words': len(self.unknown_words),
            'emerging_words': sum(1 for e in self.vocabulary.values() if e.token_type == TokenType.EMERGING),
            'top_frequent_words': sorted(
                self.word_frequency.items(), 
                key=lambda x: x[1], 
                reverse=True
            )[:10],
            'avg_meanings_per_word': np.mean([len(e.meanings) for e in self.vocabulary.values()]) if self.vocabulary else 0
        }


# 便利函数
def create_open_vocabulary() -> OpenVocabulary:
    """创建开放词汇处理器"""
    return OpenVocabulary()
