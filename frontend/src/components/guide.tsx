import { CircleHelp } from "lucide-react";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogTitle,
  DialogTrigger,
} from "./ui/dialog";
import { Button } from "./ui/button";

export default function Guide() {
  return (
    <Dialog>
      <DialogTrigger asChild>
        <Button
          variant="ghost"
          className="w-11 px-0 sm:w-auto sm:px-1"
          aria-label="Nasıl çalışır?"
        >
          <CircleHelp className="size-5!" />
          <span className="hidden sm:inline">Nasıl çalışır?</span>
        </Button>
      </DialogTrigger>
      <DialogContent>
        <DialogTitle className="text-2xl font-bold">Nasıl çalışır?</DialogTitle>
        <DialogDescription className="mt-3 muted">
          Kendi hesabını veya hazırlanmak istediğin rakibin hesabını
          inceleyebilirsin.
        </DialogDescription>
        <ol className="mt-6 space-y-5">
          {[
            [
              "Oyuncuyu seç",
              "Lichess veya Chess.com kullanıcı adını gir. Lichess sorgu sınırına ulaşırsan isteğe bağlı API anahtarını ekleyebilirsin.",
            ],
            [
              "Oyun sayısını belirle",
              "Son 10, 15, 20 veya 30 oyun motorla incelenir. Açılış ağacı en fazla 100 oyunu kullanır.",
            ],
            [
              "Raporu incele",
              "Açılışlarda rakibin rengini seç ve tahtadan devam et. Konumlar sekmesinde motorun önerisini oyunda verilen yanıtla karşılaştır. Stratejide hazırlık önerilerini bulabilirsin.",
            ],
          ].map(([title, desc], i) => (
            <li key={title}>
              <h3 className="font-bold">
                <span className="num text-primary mr-3">0{i + 1}</span>
                {title}
              </h3>
              <p className="muted mt-1">{desc}</p>
            </li>
          ))}
        </ol>
      </DialogContent>
    </Dialog>
  );
}
