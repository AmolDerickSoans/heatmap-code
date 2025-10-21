export default function MinimalPage() {
  return (
    <div className="p-4">
      <h1 className="text-3xl font-bold text-red-500">Minimal Tailwind CSS Test</h1>
      <p className="text-green-500 mt-4">If you see this text in red and green, Tailwind CSS is working!</p>
      <div className="mt-4 p-4 bg-blue-200 rounded-lg">
        <p className="text-blue-800">This should have a blue background with dark blue text</p>
      </div>
    </div>
  );
}