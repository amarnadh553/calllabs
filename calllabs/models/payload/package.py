from typing import List, Optional
from pydantic import BaseModel, HttpUrl


class PackageDetails(BaseModel):
    category_id: str
    category_name: str
    category_description: str
    code: str
    alias_name: Optional[str] = None
    type: str
    lab_name: str
    lab_location: str


class CollectionInfo(BaseModel):
    home_collection_available: bool
    home_collection_charge: int
    tat: str
    report_delivery_mode: str
    sample_collection_time_slot: List[str]
    instructions: str


class PricingInfo(BaseModel):
    b2b: str
    b2c: str
    strike_price: str
    offer_price: str


class ChildTest(BaseModel):
    name: str
    code: str
    group_name: str
    type: str
    alias_name: Optional[str] = None


class Images(BaseModel):
    package_image: Optional[HttpUrl] = None
    lab_logo: Optional[HttpUrl] = None
    instruction_image: Optional[HttpUrl] = None
    sample_collection_image: Optional[HttpUrl] = None
    report_image: Optional[HttpUrl] = None


class TestMeta(BaseModel):
    test_count: str
    ben_min: str
    ben_multiple: str
    ben_max: str
    fasting: bool
    disease_group: List[str]
    specimen_type: str


class Package(BaseModel):
    package_details: PackageDetails
    collection_info: CollectionInfo
    pricing_info: PricingInfo
    child_tests: List[ChildTest]
    images: Images
    test_meta: TestMeta


class PackageList(BaseModel):
    packages: List[Package]
