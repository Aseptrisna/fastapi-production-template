import math

from app.common.responses import MetaData


class PaginationParams:
    def __init__(self, page: int = 1, per_page: int = 20) -> None:
        self.page = max(1, page)
        self.per_page = min(max(1, per_page), 100)

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.per_page

    @property
    def limit(self) -> int:
        return self.per_page

    def meta(self, total: int) -> MetaData:
        return MetaData(
            page=self.page,
            per_page=self.per_page,
            total=total,
            total_pages=math.ceil(total / self.per_page) if self.per_page else 0,
        )
