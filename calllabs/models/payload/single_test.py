from typing import List, Optional
from pydantic import BaseModel

class TestDetails(BaseModel):
    test_id: str
    test_name: str
    test_description: str
    test_code: str
    alias_name: str
    type: str
    lab_name: str
    lab_location: str

class CollectionInfo(BaseModel):
    home_collection_available: bool
    home_collection_charge: int
    tat: str
    sample_collection_time_slot: List[str]
    instructions: str

class PricingInfo(BaseModel):
    b2b: str
    b2c: str
    strike_price: str
    offer_price: str

class Images(BaseModel):
    package_image: Optional[str]
    lab_logo: Optional[str]
    instruction_image: Optional[str]
    sample_collection_image: Optional[str]
    report_image: Optional[str]

class TestMeta(BaseModel):
    test_count: str
    ben_min: str
    ben_multiple: str
    ben_max: str
    fasting: bool
    disease_group: List[str]
    specimen_type: str

class SingleTest(BaseModel):
    test_details: TestDetails
    collection_info: CollectionInfo
    pricing_info: PricingInfo
    images: Images
    test_meta: TestMeta

class TestData(BaseModel):
    single_tests: List[SingleTest]
