from app.ai.entity_extractor import EntityExtractor

def test_entity_extraction():
    ext = EntityExtractor()
    
    res = ext.extract("move forward slowly")
    assert res.get("direction") == "FORWARD"
    assert res.get("speed") == 20
    
    res = ext.extract("navigate to the chair")
    assert res.get("object_class") == "chair"
    
    res = ext.extract("yes do it")
    assert res.get("confirmation") is True
