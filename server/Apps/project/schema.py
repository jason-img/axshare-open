from pydantic import Field, BaseModel


class BranchRollbackReq(BaseModel):
    project_id: str = Field(None, title='项目ID')
    branch: int = Field(None, title='版本分支号')
