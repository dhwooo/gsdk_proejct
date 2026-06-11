export default function Home() {
  return (
    <div className="max-w-xl">
      <h1 className="mb-3 text-xl font-bold">G-SDK / BioStar 테스트 콘솔</h1>
      <p className="text-sm text-gray-600">
        좌측 메뉴에서 기능을 선택해 수동으로 확인하거나, 상단의 테스트 러너에서
        단위 테스트를 실행하세요. 현재 모드는 우측 상단 배지에 표시됩니다
        (MOCK = 가짜 장치, 실제 gateway 연결은 2단계).
      </p>
    </div>
  );
}
