# Category Update Protection

## Overview

This document explains why category updates are not allowed in our event-driven risk score calculation system and provides the recommended workflow for changing risk categories.

## 🚫 Why Category Updates Are Not Allowed

### **Event-Driven Logic Integrity**
Our system relies on category-specific event queues and delta calculations. Allowing category updates would break this architecture:

1. **Event Ordering**: A risk moving from one category to another would need to be processed in two different queues
2. **Score Calculation**: We'd need to subtract from the old category and add to the new category atomically
3. **Race Conditions**: Multiple category changes could cause inconsistent scores
4. **Complexity**: The delta calculation logic would become much more complex

### **Technical Challenges**

#### **Event Queue Management**
```
Current: Risk A in Category X → Queue X → Process → Update Score X
Problem: Risk A moves to Category Y → Queue X AND Queue Y → ??? → Update Score X AND Y
```

#### **Score Calculation Race Conditions**
```
Time 1: Risk A (value=100) in Category X, Score X = 500
Time 2: Risk A moves to Category Y
Time 3: Risk A value changes to 150
Result: Which category gets the update? Both? Neither?
```

#### **Atomic Operations**
- Category changes would require atomic operations across multiple categories
- Current system only handles single-category operations
- Would need distributed transactions or complex rollback logic

## ✅ Recommended Workflow

### **To Change a Risk's Category:**

1. **Delete** the risk from its current category
2. **Create** a new risk in the desired category

### **Example Workflow:**
```python
# Step 1: Delete risk from current category
DELETE /risks/123
# This triggers RiskDeleted event for Category A

# Step 2: Create new risk in new category  
POST /risks
{
    "name": "Same Risk Name",
    "value": 100.0,
    "category": "Category B"
}
# This triggers RiskCreated event for Category B
```

### **Benefits of This Approach:**
- ✅ **Event Integrity**: Each operation is atomic within its category
- ✅ **Score Accuracy**: Scores are updated correctly for both categories
- ✅ **No Race Conditions**: Operations are sequential and predictable
- ✅ **Simple Logic**: No complex cross-category coordination needed

## 🛡️ Implementation Details

### **API Protection**
```python
class RiskUpdate(BaseModel):
    name: Optional[str] = None
    value: Optional[float] = None
    # Note: category updates are not allowed to maintain event-driven logic integrity
```

### **Validation Logic**
```python
# Validate that category is not being updated
if risk_update.category is not None and risk_update.category != db_risk.category:
    raise HTTPException(
        status_code=400, 
        detail="Category updates are not allowed. To change category, delete the risk and create a new one."
    )
```

### **Error Response**
```json
{
    "detail": "Category updates are not allowed. To change category, delete the risk and create a new one."
}
```

## 🧪 Testing

### **Test Scenarios**
1. **Category Update Rejection**: Verify 400 error when trying to update category
2. **Other Field Updates**: Ensure name and value can still be updated
3. **Same Category Update**: Allow updates when category is unchanged
4. **Workflow Test**: Verify delete + create workflow works correctly

### **Test Script**
```bash
python test_category_protection.py
```

## 📊 Impact Analysis

### **What This Protects:**
- ✅ Event queue ordering guarantees
- ✅ Score calculation accuracy
- ✅ System simplicity and maintainability
- ✅ Performance (no complex cross-category operations)

### **What Users Need to Know:**
- Category changes require a two-step process
- Risk IDs will change when moving categories
- Historical data is preserved through audit trails
- The workflow is designed for data integrity

## 🔄 Alternative Approaches Considered

### **1. Cross-Category Events**
- **Problem**: Complex event ordering and race conditions
- **Rejected**: Too complex for the current architecture

### **2. Distributed Transactions**
- **Problem**: Requires complex rollback mechanisms
- **Rejected**: Overkill for this use case

### **3. Event Sourcing**
- **Problem**: Complete architectural change required
- **Rejected**: Outside scope of current requirements

### **4. Two-Phase Updates**
- **Problem**: Still has race condition potential
- **Rejected**: Not significantly better than delete + create

## 🎯 Conclusion

The decision to prevent category updates is a **design choice for system integrity** rather than a technical limitation. The recommended delete + create workflow:

- ✅ Maintains event-driven architecture integrity
- ✅ Ensures accurate score calculations
- ✅ Prevents race conditions and data inconsistencies
- ✅ Keeps the system simple and maintainable
- ✅ Provides clear error messages and guidance

This approach prioritizes **data integrity and system reliability** over convenience, which is appropriate for a risk management system where accuracy is paramount.
