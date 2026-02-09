"""
Memory Module

Implements memory systems:
- Short-term memory (working memory)
- Long-term memory (episodic and semantic)
- Working memory integration
- Memory consolidation
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
from collections import OrderedDict


class MemoryType(Enum):
    """Types of memory."""
    SHORT_TERM = "short_term"
    LONG_TERM = "long_term"
    WORKING = "working"
    EPISODIC = "episodic"
    SEMANTIC = "semantic"


@dataclass
class MemoryItem:
    """Represents a memory item."""
    content: np.ndarray
    memory_type: MemoryType
    strength: float
    timestamp: float
    access_count: int
    associations: List[int]
    context: Dict


class CognitiveMemory:
    """
    Implements integrated cognitive memory system.
    """
    
    def __init__(self, short_term_capacity: int = 7,
                 long_term_capacity: int = 10000,
                 working_capacity: int = 4):
        # Capacities
        self.short_term_capacity = short_term_capacity
        self.long_term_capacity = long_term_capacity
        self.working_capacity = working_capacity
        
        # Memory stores
        self.short_term: OrderedDict = OrderedDict()
        self.long_term: List[MemoryItem] = []
        self.working: List[MemoryItem] = []
        
        # Associations (index-based)
        self.associations: Dict[int, List[int]] = {}
        
        # Consolidation parameters
        self.consolidation_threshold = 0.7
        self.decay_rate = 0.001
        self.encoding_strength = 1.0
    
    def encode_short_term(self, content: np.ndarray,
                          context: Dict = None) -> MemoryItem:
        """Encode item into short-term memory."""
        item = MemoryItem(
            content=content,
            memory_type=MemoryType.SHORT_TERM,
            strength=self.encoding_strength,
            timestamp=0.0,
            access_count=0,
            associations=[],
            context=context or {}
        )
        
        # Add to short-term (with capacity limit)
        if len(self.short_term) >= self.short_term_capacity:
            # Remove oldest item
            self.short_term.popitem(last=False)
        
        self.short_term[id(item)] = item
        
        return item
    
    def encode_working(self, content: np.ndarray,
                       task: str = None) -> MemoryItem:
        """Encode item into working memory."""
        item = MemoryItem(
            content=content,
            memory_type=MemoryType.WORKING,
            strength=1.0,
            timestamp=0.0,
            access_count=0,
            associations=[],
            context={'task': task}
        )
        
        # Add to working memory
        self.working.append(item)
        
        # Maintain capacity
        if len(self.working) > self.working_capacity:
            # Offload least important to short-term
            offloaded = self.working.pop(0)
            self.encode_short_term(offloaded.content, offloaded.context)
        
        return item
    
    def consolidate_to_long_term(self, item_id: int) -> Optional[MemoryItem]:
        """Consolidate short-term item to long-term memory."""
        if item_id not in self.short_term:
            return None
        
        item = self.short_term[item_id]
        
        # Check threshold
        if item.strength < self.consolidation_threshold:
            return None
        
        # Convert to long-term
        item.memory_type = MemoryType.LONG_TERM
        
        # Add to long-term (with capacity limit)
        if len(self.long_term) >= self.long_term_capacity:
            # Remove weakest
            weakest = min(self.long_term, key=lambda x: x.strength)
            self.long_term.remove(weakest)
        
        self.long_term.append(item)
        
        # Remove from short-term
        del self.short_term[item_id]
        
        return item
    
    def recall(self, cue: np.ndarray,
               memory_type: MemoryType = None) -> Optional[MemoryItem]:
        """Recall memory based on cue."""
        candidates = []
        
        # Select memory store
        if memory_type == MemoryType.SHORT_TERM:
            store = list(self.short_term.values())
        elif memory_type == MemoryType.LONG_TERM:
            store = self.long_term
        elif memory_type == MemoryType.WORKING:
            store = self.working
        else:
            # Search all stores
            store = list(self.short_term.values()) + self.long_term + self.working
        
        for item in store:
            similarity = self._compute_similarity(cue, item.content)
            candidates.append((item, similarity))
        
        # Best match above threshold
        candidates.sort(key=lambda x: x[1], reverse=True)
        
        if candidates and candidates[0][1] > 0.5:
            item, similarity = candidates[0]
            item.access_count += 1
            item.strength = min(1.0, item.strength + 0.01)
            return item
        
        return None
    
    def associate(self, item1_id: int,
                  item2_id: int) -> None:
        """Create association between two memories."""
        if item1_id not in self.associations:
            self.associations[item1_id] = []
        if item2_id not in self.associations:
            self.associations[item2_id] = []
        
        if item2_id not in self.associations[item1_id]:
            self.associations[item1_id].append(item2_id)
            self.associations[item2_id].append(item1_id)
    
    def retrieve_associations(self, item_id: int) -> List[MemoryItem]:
        """Retrieve associated memories."""
        associated_ids = self.associations.get(item_id, [])
        
        results = []
        for mid in associated_ids:
            for store in [self.short_term.values(), self.long_term, self.working]:
                for item in store:
                    if id(item) == mid:
                        results.append(item)
                        break
        
        return results
    
    def decay_memories(self) -> int:
        """Apply decay to all memories."""
        decayed = 0
        
        # Short-term decay
        for item_id in list(self.short_term.keys()):
            item = self.short_term[item_id]
            item.strength -= self.decay_rate * 2  # Faster decay
            if item.strength <= 0:
                del self.short_term[item_id]
                decayed += 1
        
        # Long-term decay
        for item in self.long_term[:]:
            item.strength -= self.decay_rate * 0