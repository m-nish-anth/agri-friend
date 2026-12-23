from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class FarmerProfile(Base):
    __tablename__ = "farmer_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    contact_info = Column(String)
    
    # Establish a relationship with BatchRecord
    batches = relationship("BatchRecord", back_populates="farmer")

class BatchRecord(Base):
    __tablename__ = "batch_records"
    
    id = Column(Integer, primary_key=True, index=True)
    crop_type = Column(String, index=True)
    quantity = Column(Float)
    temp = Column(Float)
    humidity = Column(Float)
    duration = Column(Float)
    predicted_risk = Column(Float)
    status = Column(String, index=True)
    
    farmer_id = Column(Integer, ForeignKey("farmer_profiles.id"))
    farmer = relationship("FarmerProfile", back_populates="batches")
